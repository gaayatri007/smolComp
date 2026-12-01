import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import ArtworkCard from "@/components/ArtworkCard";
import PageLoader from "@/components/PageLoader";
import { api, mediaUrl } from "@/lib/api";

export default function ArtistProfile() {
    const { artistSlug } = useParams();
    const [profile, setProfile] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");

    useEffect(() => {
        let active = true;
        api(`/artists/${encodeURIComponent(artistSlug)}`)
            .then((result) => { if (active) setProfile(result); })
            .catch((requestError) => { if (active) setError(requestError.message); })
            .finally(() => { if (active) setLoading(false); });
        return () => { active = false; };
    }, [artistSlug]);

    if (loading) return <PageLoader />;
    if (error || !profile) {
        return <main className="page-wrap"><div className="notice notice-error" role="alert">{error || "Artist not found."}</div><Link to="/artists">Back to the artists</Link></main>;
    }

    const { artist, artworks, exhibitions } = profile;
    return (
        <main className="page-wrap artist-profile-page">
            <Link to="/artists" className="quiet-link">← All artists</Link>
            <section className="artist-profile-hero">
                <div className="artist-profile-portrait">
                    {artist.profile_image
                        ? <img src={mediaUrl(artist.profile_image)} alt={`${artist.name}, ${artist.craft}`} />
                        : <span aria-hidden="true">{artist.name.split(/\s+/).map((part) => part[0]).slice(0, 2).join("").toUpperCase()}</span>}
                </div>
                <div>
                    <p className="eyebrow">{artist.region || "Independent practice"} · {artist.craft || "Artist"}</p>
                    <h1 className="display-title">{artist.name} <span className="artist-approved" aria-label="Approved artisan" title="Approved artisan">✓</span></h1>
                    {artist.is_demo && <span className="demo-tag artist-profile-demo">Fictional studio preview</span>}
                    <p>{artist.bio || "A maker sharing the practice and stories behind their work."}</p>
                </div>
            </section>

            {exhibitions.length > 0 && (
                <section className="content-section content-section-flush">
                    <div className="split-heading"><div><p className="eyebrow">On view</p><h2 className="display-title">Exhibitions</h2></div></div>
                    <div className="artist-exhibition-links">
                        {exhibitions.map((season) => (
                            <Link className="artist-exhibition-link" key={season.slug} to={`/exhibition/${season.slug}`}>
                                <span><strong>{season.title}</strong><small>{season.region} · {season.status}</small></span>
                                <span aria-hidden="true">↗</span>
                            </Link>
                        ))}
                    </div>
                </section>
            )}

            <section className="content-section">
                <div className="split-heading"><div><p className="eyebrow">Selected works</p><h2 className="display-title">From the studio</h2></div><span className="eyebrow">{artworks.length} works</span></div>
                {artworks.length
                    ? <div className="artwork-grid">{artworks.map((artwork) => <ArtworkCard key={artwork.id} artwork={artwork} />)}</div>
                    : <div className="empty-panel"><p>Works from this studio will appear here as they join an exhibition.</p></div>}
            </section>
        </main>
    );
}
