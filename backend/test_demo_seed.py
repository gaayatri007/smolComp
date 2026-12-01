import asyncio
import os
import sys
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

import pytest
from fastapi import HTTPException

os.environ.setdefault('MONGO_URL', 'mongodb://localhost:27017')
os.environ.setdefault('DB_NAME', 'smolcomp_test')
os.environ.setdefault('JWT_SECRET', 'test-only-secret')

import server
import seed


class FakeCollection:
    def __init__(self):
        self.documents = []

    async def find_one(self, query):
        return next(
            (doc for doc in self.documents if all(doc.get(key) == value for key, value in query.items())),
            None,
        )

    async def insert_one(self, document):
        self.documents.append(dict(document))

    async def update_one(self, query, update):
        document = await self.find_one(query)
        if document:
            document.update(update.get('$set', {}))

    async def find_one_and_update(self, query, update):
        document = await self.find_one(query)
        if document:
            document.update(update.get('$set', {}))
        return document

    async def delete_many(self, query):
        self.documents = [
            doc for doc in self.documents
            if not all(doc.get(key) == value for key, value in query.items())
        ]

    async def count_documents(self, query):
        return sum(
            1 for doc in self.documents
            if all(doc.get(key) == value for key, value in query.items())
        )

    def find(self, query):
        return FakeCursor([
            doc for doc in self.documents
            if all(doc.get(key) == value for key, value in query.items())
        ])


class FakeCursor:
    def __init__(self, documents):
        self.documents = documents

    def sort(self, *_args):
        return self

    async def to_list(self, length):
        return self.documents[:length]


def install_demo_db(monkeypatch, users=None):
    database = SimpleNamespace(
        users=users or FakeCollection(),
        purchases=FakeCollection(),
        artworks=FakeCollection(),
        payment_transactions=FakeCollection(),
        submissions=FakeCollection(),
        revelations=FakeCollection(),
        votes=FakeCollection(),
        series=FakeCollection(),
        seasons=FakeCollection(),
        blind_boxes=FakeCollection(),
        newsletters=FakeCollection(),
        newsletter_comments=FakeCollection(),
        series_reviews=FakeCollection(),
    )
    seed_catalog = AsyncMock()
    monkeypatch.setattr(server, 'db', database)
    monkeypatch.setitem(sys.modules, 'seed', SimpleNamespace(seed=seed_catalog))
    return database, seed_catalog


def test_demo_seed_uses_stable_password_and_preserves_credit_balance(monkeypatch):
    async def run():
        database, seed_catalog = install_demo_db(monkeypatch)
        assert len(server.DEMO_ACCOUNTS) == 15
        assert len({account['email'] for account in server.DEMO_ACCOUNTS}) == 15
        first = await server.admin_seed_demo(admin={})
        assert len(first['new_demo_accounts']) == 15
        assert await database.users.find_one({'email': 'asha.parmar@artist.example.com'})

        customer = await database.users.find_one({'email': 'gallery.guest@customer.example.com'})
        curator = await database.users.find_one({'email': 'demo.curator@curator.example.com'})
        assert curator['role'] == 'curator'
        assert server.verify_password(server.DEMO_PASSWORD, curator['password_hash'])
        customer['demo_credits'] = 317
        applicant = await database.users.find_one({'email': 'asha.parmar@artist.example.com'})
        applicant['status'] = 'approved'
        initial_password = next(
            item['password'] for item in first['new_demo_accounts']
            if item['email'] == customer['email']
        )

        second = await server.admin_seed_demo(admin={})
        assert len(second['new_demo_accounts']) == 15
        repeated_password = next(
            item['password'] for item in second['new_demo_accounts']
            if item['email'] == customer['email']
        )
        assert initial_password == server.DEMO_PASSWORD == repeated_password
        assert server.verify_password(repeated_password, customer['password_hash'])
        assert customer['demo_credits'] == 317
        assert applicant['status'] == 'approved'
        assert seed_catalog.await_count == 2

    asyncio.run(run())


def test_admin_overview_reports_only_inr_revenue(monkeypatch):
    async def run():
        database, _ = install_demo_db(monkeypatch)
        await database.payment_transactions.insert_one({
            'payment_status': 'paid',
            'amount': 100,
            'currency': 'usd',
        })
        await database.payment_transactions.insert_one({
            'payment_status': 'paid',
            'amount': 499,
            'currency': 'inr',
        })

        overview = await server.admin_overview(user={'_id': 'admin-one'})

        assert overview['paid_orders'] == 2
        assert overview['revenue_inr'] == 499
        assert 'revenue_usd' not in overview

    asyncio.run(run())


def test_demo_seed_rejects_existing_non_demo_email(monkeypatch):
    async def run():
        users = FakeCollection()
        await users.insert_one({
            '_id': 'existing-user',
            'email': 'irfan.khatri@artist.example.com',
            'role': 'artist',
            'is_demo': False,
        })
        _, seed_catalog = install_demo_db(monkeypatch, users=users)

        with pytest.raises(HTTPException) as error:
            await server.admin_seed_demo(admin={})

        assert error.value.status_code == 409
        seed_catalog.assert_not_awaited()

    asyncio.run(run())


def test_demo_curator_is_limited_to_content_roles():
    async def run():
        curator = {'_id': 'demo-curator', 'role': 'curator'}

        def route_guard(endpoint):
            route = next(
                route for route in server.app.routes
                if getattr(route, 'endpoint', None) is endpoint
            )
            return route.dependant.dependencies[0].call

        for endpoint in (server.admin_seasons, server.admin_newsletters):
            assert await route_guard(endpoint)(user=curator) == curator

        for endpoint in (
            server.admin_users,
            server.admin_overview,
            server.admin_seed_demo,
            server.admin_set_user_status,
            server.admin_submissions,
        ):
            with pytest.raises(HTTPException) as error:
                await route_guard(endpoint)(user=curator)
            assert error.value.status_code == 403

    asyncio.run(run())


def test_series_review_is_one_per_user_and_updates_rating(monkeypatch):
    async def run():
        database, _ = install_demo_db(monkeypatch)
        await database.series.insert_one({'_id': 'series-one', 'slug': 'series-one'})
        user = {'_id': 'customer-one', 'name': 'Sample Collector', 'role': 'customer'}

        first = await server.add_series_review(
            'series-one',
            server.SeriesReviewIn(flowers=8, body='A lovely series.'),
            user,
        )
        updated = await server.add_series_review(
            'series-one',
            server.SeriesReviewIn(flowers=10, body='Even better on a second look.'),
            user,
        )

        summary = await server.get_series_reviews('series-one')
        assert first['id'] == updated['id']
        assert summary['review_count'] == 1
        assert summary['average_flowers'] == 10
        assert summary['reviews'][0]['body'] == 'Even better on a second look.'

    asyncio.run(run())


def test_community_post_can_be_edited_by_its_author_only(monkeypatch):
    async def run():
        database, _ = install_demo_db(monkeypatch)
        author = {'_id': 'artist-one', 'name': 'Sample Artist', 'role': 'artist'}
        post = await server.create_community_post(
            server.NewsletterIn(title='Studio notes', body='First draft'),
            author,
        )
        edited = await server.edit_community_post(
            post['id'],
            server.NewsletterIn(title='Studio notes', body='Updated draft'),
            author,
        )
        assert edited['body'] == 'Updated draft'

        with pytest.raises(HTTPException) as error:
            await server.edit_community_post(
                post['id'],
                server.NewsletterIn(title='Changed by someone else', body='Not allowed'),
                {'_id': 'other-user', 'role': 'customer'},
            )
        assert error.value.status_code == 403
        assert await database.newsletters.find_one({'_id': post['id']})

    asyncio.run(run())


def test_exhibition_requires_complete_limited_blind_box_series(monkeypatch):
    async def run():
        database, _ = install_demo_db(monkeypatch)
        await database.seasons.insert_one({'_id': 'new-season', 'slug': 'new-season', 'status': 'draft'})
        await database.series.insert_one({'_id': 'new-series', 'slug': 'new-series', 'season_slug': 'new-season'})
        for index in range(5):
            await database.artworks.insert_one({
                '_id': f'piece-{index}',
                'series_slug': 'new-series',
                'rarity': 'secret' if index == 4 else 'common',
                'for_blindbox': True,
            })
        await database.blind_boxes.insert_one({'_id': 'box', 'series_slug': 'new-series', 'active': True})

        result = await server.admin_set_season_status(
            'new-season',
            server.PatchIn(status='live'),
            {},
        )
        assert result == {'ok': True}
        assert (await database.seasons.find_one({'slug': 'new-season'}))['status'] == 'live'

        await database.seasons.update_one({'slug': 'new-season'}, {'$set': {'status': 'draft'}})
        database.artworks.documents.pop()
        with pytest.raises(HTTPException) as error:
            await server.admin_set_season_status(
                'new-season',
                server.PatchIn(status='live'),
                {},
            )
        assert error.value.status_code == 400
        assert (await database.seasons.find_one({'slug': 'new-season'}))['status'] == 'draft'

    asyncio.run(run())


def test_stripe_checkout_uses_inr_and_paise_amounts(monkeypatch):
    async def run():
        database, _ = install_demo_db(monkeypatch)
        await database.blind_boxes.insert_one({
            '_id': 'box-record',
            'id': 'sample-box',
            'name': 'Sample blind box',
            'price': 499,
            'active': True,
        })
        stripe_session = SimpleNamespace(url='https://checkout.example/session', id='stripe-session')
        create_session = Mock(return_value=stripe_session)
        stripe_client = SimpleNamespace(
            v1=SimpleNamespace(
                checkout=SimpleNamespace(
                    sessions=SimpleNamespace(create=create_session),
                ),
            ),
        )
        monkeypatch.setattr(server, 'build_stripe', lambda: stripe_client)

        result = await server.checkout(
            server.CheckoutIn(box_id='sample-box', origin_url='https://gallery.example'),
            {'_id': 'collector-one', 'name': 'Sample Collector'},
        )

        stripe_payload = create_session.call_args.args[0]
        assert stripe_payload['line_items'][0]['price_data']['currency'] == 'inr'
        assert stripe_payload['line_items'][0]['price_data']['unit_amount'] == 49900
        assert result == {'checkout_url': stripe_session.url, 'session_id': stripe_session.id}
        transaction = await database.payment_transactions.find_one({'session_id': 'stripe-session'})
        assert transaction['amount'] == 499
        assert transaction['currency'] == 'inr'

    asyncio.run(run())


def test_seed_price_migration_updates_only_unchanged_legacy_values():
    async def run():
        collection = FakeCollection()
        await collection.insert_one({'_id': 'legacy', 'price': 45})
        await collection.insert_one({'_id': 'customized', 'price': 120})

        await seed.migrate_seed_price(
            collection,
            await collection.find_one({'_id': 'legacy'}),
            45,
            1800,
        )
        await seed.migrate_seed_price(
            collection,
            await collection.find_one({'_id': 'customized'}),
            45,
            1800,
        )

        assert (await collection.find_one({'_id': 'legacy'}))['price'] == 1800
        assert (await collection.find_one({'_id': 'customized'}))['price'] == 120

    asyncio.run(run())
