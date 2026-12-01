import { useCallback, useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import ArtworkCard from "@/components/ArtworkCard";
import PageLoader from "@/components/PageLoader";
import { api, formatPrice, mediaUrl } from "@/lib/api";
import { useCart } from "@/context/CartContext";
import { useAuth } from "@/context/AuthContext";

const qrImage = (value, size) => `https://api.qrserver.com/v1/create-qr-code/?size=${size}x${size}&data=${encodeURIComponent(value)}`;
const artistSlug = (name = "") => name.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");

export default function Exhibition() {
    const { slug } = useParams();
    const { addItem } = useCart();
    const { user } = useAuth();
    const [season, setSeason] = useState(null);
    const [series, setSeries] = useState([]);
    const [artworks, setArtworks] = useState([]);
    const [boxes, setBoxes] = useState([]);
    const [artists, setArtists] = useState([]);
    const [reviews, setReviews] = useState({});
    const [reviewDrafts, setReviewDrafts] = useState({});
    const [reviewBusy, setReviewBusy] = useState("");
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");
    const loadExhibition = useCallback(async (active = () => true) => {
        try {
            const [seasonData, allBoxes, approvedArtists] = await Promise.all([
                api(`/seasons/${slug === "current" ? "current" : encodeURIComponent(slug)}`),
                api("/boxes"),
                api("/artists"),
            ]);
            const seriesData = seasonData.series || [];
            const [seasonArtworks, seriesReviews] = await Promise.all([
                api(`/artworks?season=${encodeURIComponent(seasonData.season.slug)}`),
                Promise.all(seriesData.map(async (item) => [
                    item.slug,
                    await api(`/series/${encodeURIComponent(item.slug)}/reviews`),
                ])),
            ]);
            if (!active()) return;
            setSeason(seasonData.season);
            setSeries(seriesData);
            setArtworks(seasonArtworks || []);
            setArtists(approvedArtists || []);
            setReviews(Object.fromEntries(seriesReviews));
            const seriesSlugs = new Set(seriesData.map((item) => item.slug));
            setBoxes((allBoxes || []).filter((box) => seriesSlugs.has(box.series_slug)));
            setError("");
        } catch (requestError) {
            if (!active()) return;
            setError(requestError.message);
            if (/season not found/i.test(requestError.message)) setSeason(null);
        } finally {
            if (active()) setLoading(false);
        }
    }, [slug]);

    useEffect(() => {
        let mounted = true;
        const active = () => mounted;
        loadExhibition(active);
        const timer = window.setInterval(() => loadExhibition(active), 10000);
        return () => {
            mounted = false;
            window.clearInterval(timer);
        };
    }, [loadExhibition]);

    const addArtwork = (artwork) => {
        addItem({
            id: artwork.id,
            type: "artwork",
            name: artwork.title,
            kind: artwork.kind,
            artist: artwork.artist_name,
            image: artwork.image,
            price: artwork.price,
        });
    };

    const addBox = (box) => {
        addItem({ id: box.id, type: "box", name: box.name, image: box.image, price: box.price });
    };

    const submitReview = async (event, item) => {
        event.preventDefault();
        const draft = reviewDrafts[item.slug] || { flowers: "8", body: "" };
        setReviewBusy(item.slug);
        setError("");
        try {
            await api(`/series/${encodeURIComponent(item.slug)}/reviews`, {
                method: "POST",
                body: JSON.stringify({ flowers: Number(draft.flowers), body: draft.body }),
            });
            const updated = await api(`/series/${encodeURIComponent(item.slug)}/reviews`);
            setReviews((current) => ({ ...current, [item.slug]: updated }));
            setReviewDrafts((current) => ({ ...current, [item.slug]: { flowers: "8", body: "" } }));
        } catch (requestError) {
            setError(requestError.message);
        } finally {
            setReviewBusy("");
        }
    };

    if (loading) return <PageLoader />;

    return (
        <main className="page-wrap">
            {error ? (
                <div className="notice notice-error" role="alert" data-testid="exhibition-error">{error}</div>
            ) : !season ? (
                <div className="empty-panel"><h1>This exhibition is not being hosted.</h1><p>It may have been taken offline by the curator.</p></div>
            ) : (
                <>
                    <section className="season-banner">
                        {season.hero_image && <img src={mediaUrl(season.hero_image)} alt="" />}
                        <div className="season-banner-shade" />
                        <div className="season-banner-copy">
                            <p className="eyebrow">Season {String(season.number).padStart(2, "0")} · {season.region}</p>
                            <h1 className="display-title">{season.title}</h1>
                            <p>{season.description}</p>
                            <span className="season-status">{season.status === "past" ? "Exhibition complete · archive" : `${season.status} season`}</span>
                        </div>
                    </section>
                    <section className="content-section content-section-flush">
                        <div className="split-heading">
                            <div><p className="eyebrow">The makers and their methods</p><h2 className="display-title">Series in this season</h2></div>
                        </div>
                        {series.length ? (
                            <div className="series-list">
                                {series.map((item) => (
                                    <article className="series-row" id={item.slug} key={item.slug} data-testid={`series-row-${item.slug}`}>
                                        {item.cover_image && <img src={mediaUrl(item.cover_image)} alt="" loading="lazy" />}
                                        <div>
                                            <p className="eyebrow">{item.craft}</p><h3>{item.title}</h3><p>{item.description}</p>
                                            <div className="series-rating" aria-label={`${reviews[item.slug]?.average_flowers || 0} out of 10 flowers`}>
                                                <span aria-hidden="true">✿</span> {reviews[item.slug]?.average_flowers || "—"} / 10 flowers
                                                <small>{reviews[item.slug]?.review_count || 0} reviews</small>
                                            </div>
                                            {(item.packaging_material || item.packaging_story) && (
                                                <div className="series-packaging">
                                                    <p><strong>Limited blind-box edition</strong> · {artworks.filter((artwork) => artwork.series_slug === item.slug).length} pieces · {artworks.filter((artwork) => artwork.series_slug === item.slug && artwork.rarity === "secret").length} secret</p>
                                                    <p>{item.packaging_material}</p>
                                                    <p>{item.packaging_story}</p>
                                                    <div className="series-qr-links">
                                                        {item.artist_name && (
                                                            <a className="series-qr series-qr-featured" href={`/exhibition/${encodeURIComponent(season.slug)}#${encodeURIComponent(item.slug)}`} aria-label={`Open ${item.title} series story featuring ${item.artist_name}`}>
                                                                <img src={qrImage(`${window.location.origin}/exhibition/${encodeURIComponent(season.slug)}#${encodeURIComponent(item.slug)}`, 240)} alt="" loading="lazy" />
                                                                <span>Maker + series story<br /><small>{item.artist_name}</small></span>
                                                            </a>
                                                        )}
                                                        <a className="series-qr series-qr-credit" href={`/artists/${encodeURIComponent(artistSlug(item.packaging_artist || "Leela Nair"))}`} aria-label={`Read about ${item.packaging_artist || "the packaging illustrator"}`}>
                                                            <img src={qrImage(`${window.location.origin}/artists/${artistSlug(item.packaging_artist || "Leela Nair")}`, 96)} alt="" loading="lazy" />
                                                            <span>Packaging art<br /><small>{item.packaging_artist || "Digital artist"}</small></span>
                                                        </a>
                                                    </div>
                                                </div>
                                            )}
                                            <div className="series-maker-links">
                                                {[...new Set(artworks.filter((artwork) => artwork.series_slug === item.slug).map((artwork) => artwork.artist_name).filter(Boolean))]
                                                    .map((artistName) => artists.find((artist) => artist.name.toLowerCase() === artistName.toLowerCase()))
                                                    .filter(Boolean)
                                                    .map((artist) => <Link key={artist.id} to={`/artists/${encodeURIComponent(artist.slug)}`}>{artist.name} <span className="artist-approved" aria-label="Approved artisan">✓</span><span aria-hidden="true"> ↗</span></Link>)}
                                            </div>
                                            <section className="series-reviews">
                                                <h4>Collector reviews</h4>
                                                {(reviews[item.slug]?.reviews || []).slice(0, 3).map((review) => (
                                                    <blockquote key={review.id}>
                                                        <span aria-label={`${review.flowers} out of 10 flowers`}>{"✿".repeat(review.flowers)}{"·".repeat(10 - review.flowers)}</span>
                                                        <p>{review.body || "A lovely addition to the exhibition archive."}</p>
                                                        <cite>{review.author_name} · {review.author_role}</cite>
                                                    </blockquote>
                                                ))}
                                                {(user?.role === "customer" || user?.role === "artist") && (
                                                    <form className="series-review-form" onSubmit={(event) => submitReview(event, item)}>
                                                        <label>Rate this series
                                                            <select
                                                                value={reviewDrafts[item.slug]?.flowers || "8"}
                                                                onChange={(event) => setReviewDrafts((current) => ({ ...current, [item.slug]: { ...current[item.slug], flowers: event.target.value } }))}
                                                            >
                                                                {Array.from({ length: 10 }, (_, index) => index + 1).map((score) => <option key={score} value={score}>{score} / 10 flowers</option>)}
                                                            </select>
                                                        </label>
                                                        <label>Your review
                                                            <textarea
                                                                maxLength={2000}
                                                                rows={2}
                                                                value={reviewDrafts[item.slug]?.body || ""}
                                                                onChange={(event) => setReviewDrafts((current) => ({ ...current, [item.slug]: { ...current[item.slug], body: event.target.value } }))}
                                                                placeholder="Share a note about this series"
                                                            />
                                                        </label>
                                                        <button className="button button-small" disabled={reviewBusy === item.slug}>{reviewBusy === item.slug ? "Saving..." : "Save review"}</button>
                                                    </form>
                                                )}
                                            </section>
                                        </div>
                                    </article>
                                ))}
                            </div>
                        ) : <div className="empty-panel"><p>No series have been published for this season.</p></div>}
                    </section>

                    <section className="content-section content-section-muted">
                        <div className="split-heading">
                            <div><p className="eyebrow">The collection</p><h2 className="display-title">Works from the season</h2></div>
                            <span className="eyebrow">{artworks.length} works</span>
                        </div>
                        {artworks.length ? (
                            <div className="artwork-grid">
                                {artworks.map((artwork) => (
                                    <ArtworkCard
                                        key={artwork.id}
                                        artwork={artwork}
                                        onBuy={artwork.for_blindbox ? undefined : addArtwork}
                                    />
                                ))}
                            </div>
                        ) : <div className="empty-panel"><p>The collection is being curated. Please return soon.</p></div>}
                    </section>

                    {boxes.length > 0 && (
                        <section className="content-section">
                            <div className="split-heading">
                                <div><p className="eyebrow">A sealed piece of the season</p><h2 className="display-title">Blind boxes</h2></div>
                            </div>
                            <div className="box-grid">
                                {boxes.map((box) => (
                                    <article className="box-card" key={box.id}>
                                        <div className="box-card-art">{box.image ? <img src={mediaUrl(box.image)} alt="" /> : <span>01</span>}</div>
                                        <div className="box-card-copy">
                                            <h3>{box.name}</h3><p>{formatPrice(box.price)} · Common, rare, or secret</p>
                                            <button className="button button-small" onClick={() => addBox(box)} type="button" data-testid={`exhibition-buy-box-${box.id}`}>Add to basket</button>
                                        </div>
                                    </article>
                                ))}
                            </div>
                        </section>
                    )}
                </>
            )}
        </main>
    );
}
