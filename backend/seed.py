import asyncio
import uuid
from datetime import datetime, timedelta, timezone

from server import db, now_utc

IMG = {
    'gallery_exhibition': 'https://images.unsplash.com/photo-1637578035851-c5b169722de1?crop=entropy&cs=srgb&fm=jpg&q=85',
    'gallery_artwork': 'https://images.unsplash.com/photo-1606819717115-9159c900370b?crop=entropy&cs=srgb&fm=jpg&q=85',
    'textile_pattern': 'https://images.unsplash.com/photo-1720982892402-5380e855320c?crop=entropy&cs=srgb&fm=jpg&q=85',
    'textile_thread': 'https://images.unsplash.com/photo-1641305534843-b7447fbc1c21?crop=entropy&cs=srgb&fm=jpg&q=85',
    'embroidered_fabric': 'https://images.unsplash.com/photo-1701964620963-4dcaab6d020f?crop=entropy&cs=srgb&fm=jpg&q=85',
    'craftsman_hands': 'https://images.unsplash.com/photo-1655376407042-b35a5c396cae?crop=entropy&cs=srgb&fm=jpg&q=85',
    'rug_fringe_hands': 'https://images.unsplash.com/photo-1773847099204-238d283b2845?crop=entropy&cs=srgb&fm=jpg&q=85',
    'handloom_sunlit': 'https://images.unsplash.com/photo-1786871204247-60f342ae81a8?crop=entropy&cs=srgb&fm=jpg&q=85',
    'yarn_ladder': 'https://images.unsplash.com/photo-1669556289350-0e2480fe190e?crop=entropy&cs=srgb&fm=jpg&q=85',
    'weaver_bw': 'https://images.unsplash.com/photo-1640292343595-889db1c8262e?crop=entropy&cs=srgb&fm=jpg&q=85',
    'pots_table': 'https://images.unsplash.com/photo-1697410154066-7bedf97b8e9a?crop=entropy&cs=srgb&fm=jpg&q=85',
    'vase_closeup': 'https://images.unsplash.com/photo-1726491079206-36a02e6c9cbb?crop=entropy&cs=srgb&fm=jpg&q=85',
    'pot_yard': 'https://images.unsplash.com/photo-1671167051711-1fcc8ddd7d40?crop=entropy&cs=srgb&fm=jpg&q=85',
    'pots_pile': 'https://images.unsplash.com/photo-1697410154169-b2bbf83758e6?crop=entropy&cs=srgb&fm=jpg&q=85',
    'terracotta_vases': 'https://images.unsplash.com/photo-1631125915902-d8abe9225ff2?crop=entropy&cs=srgb&fm=jpg&q=85',
    'pottery_studio': 'https://images.unsplash.com/photo-1595351298020-038700609878?crop=entropy&cs=srgb&fm=jpg&q=85',
    'textiles_pottery': 'https://images.unsplash.com/photo-1493106641515-6b5631de4bb9?crop=entropy&cs=srgb&fm=jpg&q=85',
}


async def migrate_seed_price(collection, existing, old_price, new_price):
    if existing.get('price') == old_price:
        await collection.update_one(
            {'_id': existing['_id'], 'price': old_price},
            {'$set': {'price': new_price}},
        )


async def seed(include_demo_users=True):
    # ---------- seasons ----------
    seasons = [
        {
            'slug': 'dharwad-season', 'number': 3, 'title': 'Dharwad: A Season in Bloom', 'region': 'Dharwad, Karnataka',
            'country': 'India', 'description': 'A completed fictional exhibition celebrating Kasuti embroidery, wooden toys, special cushions, colorful woven baskets, and sarees. The limited blind-box season is now part of the archive.',
            'hero_image': IMG['embroidered_fabric'], 'status': 'past',
            'start_date': (now_utc() - timedelta(days=180)).isoformat(), 'end_date': (now_utc() - timedelta(days=120)).isoformat(),
        },
        {
            'slug': 'awadh-pilot', 'number': 0, 'title': 'The Awadh Pilot', 'region': 'Awadh, Uttar Pradesh',
            'country': 'India', 'description': 'Our first letterbox of contracts. Chikankari whispers and zardozi glints — gone in nineteen days.',
            'hero_image': IMG['gallery_artwork'], 'status': 'past',
            'start_date': (now_utc() - timedelta(days=130)).isoformat(), 'end_date': (now_utc() - timedelta(days=85)).isoformat(),
        },
        {
            'slug': 'kutch-resonance', 'number': 1, 'title': 'Kutch Resonance', 'region': 'Kutch, Gujarat',
            'country': 'India', 'description': 'An archived exhibition of block print, thread, oil, metal and clay from Kutch.',
            'hero_image': IMG['gallery_exhibition'], 'status': 'past',
            'start_date': (now_utc() - timedelta(days=15)).isoformat(), 'end_date': (now_utc() + timedelta(days=45)).isoformat(),
        },
        {
            'slug': 'bengal-jamdani', 'number': 2, 'title': 'The Bengal Jamdani Drop', 'region': 'Shantipur, West Bengal',
            'country': 'India', 'description': "A preview of airy Jamdani motifs and the hands that weave them into Bengal's next exhibition.",
            'hero_image': IMG['textile_pattern'], 'status': 'upcoming',
            'start_date': (now_utc() + timedelta(days=30)).isoformat(), 'end_date': (now_utc() + timedelta(days=90)).isoformat(),
        },
    ]
    for s in seasons:
        if not await db.seasons.find_one({'slug': s['slug']}):
            await db.seasons.insert_one({**s, '_id': s['slug'], 'created_at': now_utc()})
    await db.seasons.update_one({'slug': 'kutch-resonance'}, {'$set': {'status': 'past'}})

    # ---------- series ----------
    series = [
        {'slug': 'ajrakh-futures', 'season_slug': 'kutch-resonance', 'title': 'Ajrakh Futures', 'craft': 'Ajrakh Block Printing', 'cover_image': IMG['textile_pattern'], 'kind': 'seasonal', 'description': 'Sixteen stages of resist-printing in indigo and madder. Irfan Khatri\'s family has printed the same twelve motifs for nine generations — Season I asks what the thirteenth looks like.'},
        {'slug': 'rabari-thread', 'season_slug': 'kutch-resonance', 'title': 'Rabari Thread', 'craft': 'Rabari Embroidery', 'cover_image': IMG['embroidered_fabric'], 'kind': 'seasonal', 'description': 'Mirror-work and dense counted thread from the Rabari shepherding communities of central Kutch. Every stitch chart is memorised, never written.'},
        {'slug': 'rogan-light', 'season_slug': 'kutch-resonance', 'title': 'Rogan Light', 'craft': 'Rogan Art', 'cover_image': IMG['craftsman_hands'], 'kind': 'seasonal', 'description': 'Castor oil boiled for eleven hours, stretched into a lacquer thread, painted half-pressed on cloth. A surviving art of fewer than a dozen households.'},
        {'slug': 'bell-metal-echoes', 'season_slug': 'kutch-resonance', 'title': 'Bell Metal Echoes', 'craft': 'Bell Metal Casting', 'cover_image': IMG['pots_pile'], 'kind': 'seasonal', 'description': 'The Lohar smiths of Zura fold scrap iron into copper and brass bells, tuned by ear against the rhythm of their own anvils.'},
        {'slug': 'kutch-clay', 'season_slug': 'kutch-resonance', 'title': 'Kutch Clay', 'craft': 'Kutch Pottery', 'cover_image': IMG['terracotta_vases'], 'kind': 'seasonal', 'description': 'River clay, camel-hair brushes, motifs older than the village names. Fired once, kept forever.'},
        {'slug': 'jamdani-crossings', 'season_slug': 'bengal-jamdani', 'title': 'Jamdani Crossings', 'craft': 'Bengal Jamdani Weaving', 'cover_image': IMG['textile_pattern'], 'kind': 'seasonal', 'description': 'A fictional preview collection of woven motifs from Shantipur, West Bengal.'},
        {'slug': 'perennial-loom', 'season_slug': '', 'title': 'The Perennial Loom', 'craft': 'Timeless Collection', 'cover_image': IMG['handloom_sunlit'], 'kind': 'timeless', 'description': 'Not everything closes when a season ends. These makers chose to keep their work in the light, all year round — buyable, countable, restocked by hand.'},
        {'slug': 'chikankari-dusk', 'season_slug': 'awadh-pilot', 'title': 'Chikankari Dusk', 'craft': 'Chikankari', 'cover_image': IMG['gallery_artwork'], 'kind': 'seasonal', 'description': 'The pilot series that started smolComp. Shadow-work on mul cotton. Archived, sold out, remembered.'},
        {'slug': 'kasuti-living-lines', 'season_slug': 'dharwad-season', 'title': 'Kasuti: Living Lines', 'craft': 'Kasuti embroidery', 'cover_image': IMG['embroidered_fabric'], 'kind': 'seasonal', 'artist_name': 'Mira Khatri', 'description': 'A fictional five-piece Kasuti-inspired series, finished as a limited blind-box edition. The secret fifth pattern is kept in the vault.', 'packaging_material': 'Recycled paperboard sleeve and molded-pulp cradle; no plastic window.', 'packaging_artist': 'Leela Nair', 'packaging_story': 'The sleeve repeats a tiny grid from the series; a large maker-and-series QR sits outside, with a smaller illustrator credit QR inside. Leela is a fictional digital illustrator.'},
        {'slug': 'dharwad-woodland-toys', 'season_slug': 'dharwad-season', 'title': 'Woodland Pocket Toys', 'craft': 'Wooden toys', 'cover_image': IMG['craftsman_hands'], 'kind': 'seasonal', 'artist_name': 'Asha Parmar', 'description': 'Five fictional wooden toy designs made for a small, limited blind-box run, including one hidden companion.', 'packaging_material': 'Recycled kraft board, paper tape, and a fitted recycled-paper nest.', 'packaging_artist': 'Leela Nair', 'packaging_story': 'The outside QR opens the maker and series story; a smaller QR on the inner flap credits the packaging illustrator. Leela is a fictional digital illustrator.'},
        {'slug': 'dharwad-soft-studies', 'season_slug': 'dharwad-season', 'title': 'Soft Studies', 'craft': 'Special cushions', 'cover_image': IMG['textile_pattern'], 'kind': 'seasonal', 'artist_name': 'Devendra Rathwa', 'description': 'Five fictional cushion studies with hand-finished details, released as a limited blind-box series with one secret motif.', 'packaging_material': 'Recycled board wrap with a reusable cotton tie and a paper-protective insert.', 'packaging_artist': 'Leela Nair', 'packaging_story': 'A large QR links to the maker and collection story; a compact QR credits the digital packaging artist. Leela is a fictional digital illustrator.'},
        {'slug': 'dharwad-woven-color', 'season_slug': 'dharwad-season', 'title': 'Woven Color Basketlets', 'craft': 'Colorful woven baskets', 'cover_image': IMG['yarn_ladder'], 'kind': 'seasonal', 'artist_name': 'Nandini Das', 'description': 'Five fictional miniature basket forms, woven in a bright palette and packed as a limited blind-box series with one secret colorway.', 'packaging_material': 'Recycled paperboard box with a paper-pulp cradle and water-based ink.', 'packaging_artist': 'Leela Nair', 'packaging_story': 'The large QR tells the maker and series story; a smaller one gives credit to the packaging illustrator. Leela is a fictional digital illustrator.'},
        {'slug': 'dharwad-saree-stories', 'season_slug': 'dharwad-season', 'title': 'Saree Stories', 'craft': 'Sarees', 'cover_image': IMG['handloom_sunlit'], 'kind': 'seasonal', 'artist_name': 'Rupa Das', 'description': 'Five fictional limited-edition saree studies, represented as blind-box discoveries with one secret border design.', 'packaging_material': 'Recycled paperboard folder with a protective recycled-paper wrap.', 'packaging_artist': 'Leela Nair', 'packaging_story': 'A large series QR leads to the maker story, paired with a smaller digital-artist credit QR. Leela is a fictional digital illustrator.'},
    ]
    for s in series:
        if not await db.series.find_one({'slug': s['slug']}):
            await db.series.insert_one({**s, '_id': s['slug'], 'status': 'active', 'created_at': now_utc()})

    # ---------- artworks ----------
    def aw(series_slug, season_slug, title, kind, rarity, price, image, artist, desc, hint='', for_box=True, timeless=False, status='available'):
        doc = {
            '_id': str(uuid.uuid4()), 'id': str(uuid.uuid4()),
            'series_slug': series_slug, 'season_slug': season_slug, 'title': title, 'kind': kind,
            'description': desc, 'image': image, 'price': price, 'artist_name': artist, 'artist_bio': '',
            'rarity': rarity, 'for_blindbox': for_box, 'timeless': timeless, 'hint': hint, 'status': status,
            'created_at': now_utc(),
        }
        return doc

    artworks = [
        # Ajrakh Futures — Irfan Khatri
        aw('ajrakh-futures', 'kutch-resonance', 'Indigo Contradiction', 'block print', 'common', 1800, IMG['textile_thread'], 'Irfan Khatri', 'Twin resist prints from the same teak block, dyed minutes apart. The indigo never matches, and that is the point.'),
        aw('ajrakh-futures', 'kutch-resonance', 'Crimson Reversal', 'block print', 'common', 1800, IMG['yarn_ladder'], 'Irfan Khatri', 'Madder red printed against its own negative. Hang it against daylight and it flips.'),
        aw('ajrakh-futures', 'kutch-resonance', 'The Ninth Imprint', 'block print', 'rare', 2400, IMG['handloom_sunlit'], 'Irfan Khatri', 'Eight motifs are public property. The ninth exists on two lengths of cloth in the world.', '', True),
        aw('ajrakh-futures', 'kutch-resonance', 'Ajrakh Zero', 'block print', 'secret', None, '', 'Irfan Khatri', 'The piece the family printed once and argues about.', 'Printed in a colour mixed only at 3 a.m. — the hour between two dawns. One impression exists.'),
        # Rabari Thread — Lila Rabari
        aw('rabari-thread', 'kutch-resonance', 'Mirror Orbit', 'embroidery', 'common', 1600, IMG['rug_fringe_hands'], 'Lila Rabari', 'Eleven mirrors, eleven orbits of herringbone. Reads like a star chart from a moving cart.'),
        aw('rabari-thread', 'kutch-resonance', 'Kamadi Field', 'embroidery', 'common', 1600, IMG['textiles_pottery'], 'Lila Rabari', 'The beetle motif stitched at field-density. Rabari girls once hid love letters in the count.'),
        aw('rabari-thread', 'kutch-resonance', "Grandmother's Knot", 'embroidery', 'rare', 2200, IMG['weaver_bw'], 'Lila Rabari', 'A knot taught by touch alone. Lila\'s grandmother is the last in the line who ties it.'),
        aw('rabari-thread', 'kutch-resonance', 'The Thirteenth Stitch', 'embroidery', 'secret', None, '', 'Lila Rabari', 'Stitched entirely at night, over one desert winter.', 'Village elders say it hums when the desert wind passes through it. Nobody has disagreed.'),
        # Rogan Light — Ganesh Bihari
        aw('rogan-light', 'kutch-resonance', 'Thread of Gold', 'rogan art', 'common', 2800, IMG['vase_closeup'], 'Ganesh Bihari', 'One continuous oil thread, never lifted. Folded once at the centre to keep the luck in.'),
        aw('rogan-light', 'kutch-resonance', 'Half-Lotus Ember', 'rogan art', 'rare', 3600, IMG['gallery_artwork'], 'Ganesh Bihari', 'The lotus caught mid-bloom, pressed with a stylus instead of a brush.'),
        aw('rogan-light', 'kutch-resonance', 'Rogan Noir', 'rogan art', 'secret', None, '', 'Ganesh Bihari', 'Boiled castor oil, iron oxide, and one refusal.', 'Painted with an oil so dark it drinks the spotlight. Returned once — by its own maker.'),
        # Bell Metal Echoes — Karim Lohar
        aw('bell-metal-echoes', 'kutch-resonance', 'Anvil Song', 'bell metal', 'common', 2600, IMG['pottery_studio'], 'Karim Lohar', 'A ceremonial bell tuned low, for doorways and slow mornings.'),
        aw('bell-metal-echoes', 'kutch-resonance', 'Twin Bells of Bhuj', 'bell metal', 'rare', 3800, IMG['pot_yard'], 'Karim Lohar', 'Two bells cast from the same scrap. Struck together, they hold a single note.'),
        aw('bell-metal-echoes', 'kutch-resonance', 'The Bell That Forgot Its Sound', 'bell metal', 'secret', None, '', 'Karim Lohar', 'Cast on an eclipse day, against every rule of the workshop.', 'It strikes a note you remember but have never heard. The smith refuses to ring it twice.'),
        # Kutch Clay — Devi Kumbhar
        aw('kutch-clay', 'kutch-resonance', 'Desert Vessel I', 'pottery', 'common', 1200, IMG['pots_table'], 'Devi Kumbhar', 'Water-carry form in river clay, brushed with the village\'s oldest border pattern.'),
        aw('kutch-clay', 'kutch-resonance', 'Water Carrier', 'pottery', 'common', 1200, IMG['pot_yard'], 'Devi Kumbhar', 'The shape every Kutchi courtyard knows. Fired once, kept forever.'),
        aw('kutch-clay', 'kutch-resonance', 'The Unfired Form', 'pottery', 'secret', None, '', 'Devi Kumbhar', 'It has never met the kiln.', 'Never touched a kiln. It holds its shape out of stubbornness alone.'),
        # Timeless — direct buy
        aw('perennial-loom', '', 'Marble Churn', 'pottery', 'common', 8500, IMG['vase_closeup'], 'Meera Ali', 'A year-round throwing series: eight vessels a season, no more.', '', False, True),
        aw('perennial-loom', '', 'Loomed Horizon', 'textile', 'common', 12000, IMG['handloom_sunlit'], 'Meera Ali', 'Woven on the sunlit loom when the studio is quiet. Restocked by hand, never by machine.', '', False, True),
        aw('perennial-loom', '', 'Studio Ember', 'rogan art', 'common', 7000, IMG['rug_fringe_hands'], 'Ganesh Bihari', 'Small rogan studies kept permanently in the light of the shop.', '', False, True),
        # Past season (sold out archive)
        aw('chikankari-dusk', 'awadh-pilot', 'Shadow Vine Kurta', 'embroidery', 'common', 3800, IMG['textile_pattern'], 'Shabana Devi', 'Shadow-work vine on mul cotton. Archived with the pilot season.', '', False, False, 'sold_out'),
        aw('chikankari-dusk', 'awadh-pilot', 'Silver Noon Dupatta', 'embroidery', 'rare', 5500, IMG['textile_thread'], 'Shabana Devi', 'Zardozi noonlight on the border. The pilot\'s rare piece — sold out in week two.', '', False, False, 'sold_out'),
        # Upcoming exhibition preview — fictional demo work
        aw('jamdani-crossings', 'bengal-jamdani', 'Riverlight Motif', 'Jamdani weaving', 'common', 2800, IMG['textile_pattern'], 'Rupa Das', 'A fictional demo piece showing the upcoming Bengal exhibition collection.', '', False),
        aw('jamdani-crossings', 'bengal-jamdani', 'Monsoon Lattice', 'Jamdani weaving', 'rare', 3900, IMG['textile_thread'], 'Rupa Das', 'A fictional sample work for previewing the next regional drop.', '', False),
    ]
    dharwad_series = [
        ('kasuti-living-lines', 'Kasuti embroidery', 'Mira Khatri', IMG['embroidered_fabric'], [
            ('Red Earth Grid', 'common', 850, 'A fictional Kasuti-inspired grid in warm red and cream.'),
            ('Moonlit Window', 'common', 950, 'A fictional counted pattern with a quiet central opening.'),
            ('Returning Vine', 'common', 1100, 'A fictional reversible stitch path that loops back on itself.'),
            ('Temple Courtyard', 'rare', 1500, 'A fictional dense border study with a small central medallion.'),
            ('The Uncounted Flower', 'secret', None, 'A secret fictional motif, produced as one hidden edition.'),
        ]),
        ('dharwad-woodland-toys', 'Wooden toys', 'Asha Parmar', IMG['craftsman_hands'], [
            ('Pocket Parrot', 'common', 650, 'A fictional palm-sized painted bird with a gentle rocking base.'),
            ('Little Bullock Cart', 'common', 750, 'A fictional toy cart with rounded wheels and a bright canopy.'),
            ('Rain Drum', 'common', 850, 'A fictional wooden shaker with a soft, rolling sound.'),
            ('Story Horse', 'rare', 1200, 'A fictional carved horse with a hand-painted saddle.'),
            ('The Night Kite', 'secret', None, 'A secret fictional toy with a tiny crescent painted underneath.'),
        ]),
        ('dharwad-soft-studies', 'Cushion covers', 'Devendra Rathwa', IMG['textile_pattern'], [
            ('Mango Shade', 'common', 1500, 'A fictional cushion cover with a sun-warmed mango palette.'),
            ('Rain on Red Soil', 'common', 1700, 'A fictional pattern of fine lines crossing a deep rust field.'),
            ('Evening Courtyard', 'common', 1900, 'A fictional soft study in indigo, cream, and muted green.'),
            ('Festival Window', 'rare', 2400, 'A fictional cushion with a richly layered corner motif.'),
            ('The Quiet Seat', 'secret', None, 'A secret fictional cushion design with a hidden border detail.'),
        ]),
        ('dharwad-woven-color', 'Woven baskets', 'Nandini Das', IMG['yarn_ladder'], [
            ('Sunrise Coil', 'common', 600, 'A fictional small basket in a bright sunrise palette.'),
            ('Blue Market Morning', 'common', 700, 'A fictional woven basket with alternating blue and cream bands.'),
            ('Marigold Loop', 'common', 850, 'A fictional basket form with a vivid yellow rim.'),
            ('Green Thread Map', 'rare', 1100, 'A fictional basket with a winding green stripe.'),
            ('The Hidden Colorway', 'secret', None, 'A secret fictional basket in a colorway not shown in the series preview.'),
        ]),
        ('dharwad-saree-stories', 'Saree studies', 'Rupa Das', IMG['handloom_sunlit'], [
            ('First Light Border', 'common', 2500, 'A fictional saree study with a fine, light-catching edge.'),
            ('Monsoon Checks', 'common', 2800, 'A fictional woven study of rain-dark checks and pale threads.'),
            ('Indigo Passage', 'common', 3200, 'A fictional saree panel in layered indigo tones.'),
            ('Festival Goldline', 'rare', 4500, 'A fictional festive border study with a restrained golden line.'),
            ('The Secret Pallu', 'secret', None, 'A secret fictional saree detail, revealed only in its blind box.'),
        ]),
    ]
    for series_slug, kind, artist, image, pieces in dharwad_series:
        for index, (title, rarity, price, description) in enumerate(pieces):
            item = aw(
                series_slug, 'dharwad-season', title, kind.lower(), rarity, price, image, artist,
                description, '', True, False, 'sold_out',
            )
            item.update({
                'edition_size': 3 if rarity == 'secret' else (8 if rarity == 'rare' else 18),
                'remaining_quantity': 0,
                'piece_number': index + 1,
                'fictional_demo': True,
            })
            artworks.append(item)

    legacy_artwork_prices = {
        'Indigo Contradiction': 45, 'Crimson Reversal': 45, 'The Ninth Imprint': 60,
        'Mirror Orbit': 40, 'Kamadi Field': 40, "Grandmother's Knot": 58,
        'Thread of Gold': 65, 'Half-Lotus Ember': 85, 'Anvil Song': 70,
        'Twin Bells of Bhuj': 95, 'Desert Vessel I': 35, 'Water Carrier': 35,
        'Marble Churn': 180, 'Loomed Horizon': 240, 'Studio Ember': 150,
        'Shadow Vine Kurta': 55, 'Silver Noon Dupatta': 75,
        'Riverlight Motif': 68, 'Monsoon Lattice': 92,
        'Red Earth Grid': 38, 'Moonlit Window': 42, 'Returning Vine': 45, 'Temple Courtyard': 58,
        'Pocket Parrot': 32, 'Little Bullock Cart': 36, 'Rain Drum': 34, 'Story Horse': 48,
        'Mango Shade': 44, 'Rain on Red Soil': 46, 'Evening Courtyard': 49, 'Festival Window': 62,
        'Sunrise Coil': 29, 'Blue Market Morning': 31, 'Marigold Loop': 34, 'Green Thread Map': 42,
        'First Light Border': 78, 'Monsoon Checks': 84, 'Indigo Passage': 88, 'Festival Goldline': 105,
    }
    for a in artworks:
        existing = await db.artworks.find_one({'title': a['title']})
        if existing:
            old_price = legacy_artwork_prices.get(a['title'])
            if old_price is not None:
                await migrate_seed_price(db.artworks, existing, old_price, a.get('price'))
        else:
            await db.artworks.insert_one(a)

    # ---------- blind boxes ----------
    boxes = [
        {'series_slug': 'ajrakh-futures', 'name': 'The Ajrakh Box', 'price': 699, 'image': IMG['textile_pattern']},
        {'series_slug': 'rabari-thread', 'name': 'The Rabari Bundle', 'price': 599, 'image': IMG['embroidered_fabric']},
        {'series_slug': 'rogan-light', 'name': 'The Rogan Reliquary', 'price': 899, 'image': IMG['craftsman_hands']},
        {'series_slug': 'bell-metal-echoes', 'name': "The Bellfounder's Box", 'price': 799, 'image': IMG['pots_pile']},
        {'series_slug': 'kutch-clay', 'name': 'The Clay Luckpot', 'price': 499, 'image': IMG['terracotta_vases']},
        {'series_slug': 'chikankari-dusk', 'name': 'The Chikankari Letterbox', 'price': 799, 'image': IMG['gallery_artwork'], 'active': False},
        {'series_slug': 'kasuti-living-lines', 'name': 'Kasuti: Living Lines blind box', 'price': 499, 'image': IMG['embroidered_fabric'], 'active': False},
        {'series_slug': 'dharwad-woodland-toys', 'name': 'Woodland Pocket Toys blind box', 'price': 399, 'image': IMG['craftsman_hands'], 'active': False},
        {'series_slug': 'dharwad-soft-studies', 'name': 'Soft Studies blind box', 'price': 699, 'image': IMG['textile_pattern'], 'active': False},
        {'series_slug': 'dharwad-woven-color', 'name': 'Woven Color Basketlets blind box', 'price': 449, 'image': IMG['yarn_ladder'], 'active': False},
        {'series_slug': 'dharwad-saree-stories', 'name': 'Saree Stories blind box', 'price': 1299, 'image': IMG['handloom_sunlit'], 'active': False},
    ]
    legacy_box_prices = {
        'ajrakh-futures': 29, 'rabari-thread': 24, 'rogan-light': 34,
        'bell-metal-echoes': 27, 'kutch-clay': 19, 'chikankari-dusk': 22,
        'kasuti-living-lines': 28, 'dharwad-woodland-toys': 24,
        'dharwad-soft-studies': 32, 'dharwad-woven-color': 21,
        'dharwad-saree-stories': 46,
    }
    for b in boxes:
        existing = await db.blind_boxes.find_one({'series_slug': b['series_slug']})
        if existing:
            old_price = legacy_box_prices.get(b['series_slug'])
            if old_price is not None:
                await migrate_seed_price(db.blind_boxes, existing, old_price, b['price'])
        else:
            await db.blind_boxes.insert_one({
                '_id': str(uuid.uuid4()), 'id': str(uuid.uuid4()),
                **b, 'weight_common': 60, 'weight_rare': 30, 'weight_secret': 10,
                'active': b.get('active', True), 'created_at': now_utc(),
            })
    archived_series = [item['slug'] for item in series if item['season_slug'] in ('dharwad-season', 'kutch-resonance')]
    await db.blind_boxes.update_many({'series_slug': {'$in': archived_series}}, {'$set': {'active': False}})
    await db.artworks.update_many(
        {'season_slug': {'$in': ['dharwad-season', 'kutch-resonance']}, 'rarity': {'$ne': 'secret'}},
        {'$set': {'status': 'sold_out', 'remaining_quantity': 0}},
    )

    # ---------- polls ----------
    if not await db.polls.count_documents({}):
        await db.polls.insert_one({
            '_id': 'poll-season-two', 'question': 'Where should Season II open?',
            'description': 'The region with the loudest chorus gets our next letterbox of contracts. Vote, then tell the others.',
            'options': [
                {'id': 'bengal-jamdani', 'label': 'Bengal Jamdani', 'votes': 0},
                {'id': 'bastar-dhokra', 'label': 'Bastar Dhokra', 'votes': 0},
                {'id': 'ladakh-woodcarving', 'label': 'Ladakh Woodcarving', 'votes': 0},
                {'id': 'kerala-mural', 'label': 'Kerala Mural Art', 'votes': 0},
            ],
            'active': True, 'created_at': now_utc(),
        })
        await db.polls.insert_one({
            '_id': 'poll-vault-rumours', 'question': 'What should the Vault whisper about next?',
            'description': 'The secret pieces have Rumours. Help us decide which one grows.',
            'options': [
                {'id': 'secret-saree', 'label': 'A secret saree', 'votes': 0},
                {'id': 'secret-toys', 'label': 'Secret toys', 'votes': 0},
                {'id': 'secret-person', 'label': 'A secret collaborator — a person', 'votes': 0},
                {'id': 'fewer-secrets', 'label': 'Fewer secrets, louder ones', 'votes': 0},
            ],
            'active': True, 'created_at': now_utc(),
        })
        # warm the bars with seeded community votes
        seed_votes = [
            ('poll-season-two', 'bengal-jamdani', 14), ('poll-season-two', 'bastar-dhokra', 9),
            ('poll-season-two', 'ladakh-woodcarving', 4), ('poll-season-two', 'kerala-mural', 7),
            ('poll-vault-rumours', 'secret-saree', 12), ('poll-vault-rumours', 'secret-toys', 6),
            ('poll-vault-rumours', 'secret-person', 9), ('poll-vault-rumours', 'fewer-secrets', 3),
        ]
        for poll_id, option_id, n in seed_votes:
            for _ in range(n):
                await db.votes.insert_one({
                    '_id': str(uuid.uuid4()), 'poll_id': poll_id, 'option_id': option_id,
                    'user_id': str(uuid.uuid4()), 'created_at': now_utc(),
                })

    # ---------- a pending artist submission from Mira ----------
    if not await db.submissions.count_documents({}):
        mira = await db.users.find_one({'email': 'mira.artisan@smolcomp.art'})
        if mira:
            await db.submissions.insert_one({
                '_id': str(uuid.uuid4()), 'artist_id': mira['_id'], 'artist_name': 'Mira Khatri',
                'artist_craft': 'Ajrakh Block Printing', 'title': 'Indigo Sequence No. 4',
                'series_slug': 'ajrakh-futures', 'kind': 'block print',
                'description': 'Fourth in the sequence — the motif that only appears when the cloth dries overnight.',
                'price': 52, 'rarity': 'rare', 'image': IMG['textile_thread'], 'status': 'pending', 'created_at': now_utc(),
            })

    print('Seed complete:', await db.seasons.count_documents({}), 'seasons,',
          await db.artworks.count_documents({}), 'artworks,',
          await db.blind_boxes.count_documents({}), 'boxes,',
          await db.polls.count_documents({}), 'polls')


if __name__ == '__main__':
    asyncio.run(seed())
