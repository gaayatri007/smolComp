import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import ArtworkCard from "@/components/ArtworkCard";
import PageLoader from "@/components/PageLoader";
import SectionHeading from "@/components/SectionHeading";
import { api } from "@/lib/api";
import { useAuth } from "@/context/AuthContext";

export default function Account() {
    const { user } = useAuth();
    const [revelations, setRevelations] = useState([]);
    const [purchases, setPurchases] = useState([]);
    const [recommendations, setRecommendations] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");
    const [openingId, setOpeningId] = useState("");

    const loadAccount = async () => {
        const [myRevelations, myPurchases, myRecommendations] = await Promise.all([
            api("/my/revelations"),
            api("/my/purchases"),
            api("/my/recommendations"),
        ]);
        setRevelations(myRevelations);
        setPurchases(myPurchases);
        setRecommendations(myRecommendations);
    };

    useEffect(() => {
        let active = true;
        Promise.all([api("/my/revelations"), api("/my/purchases"), api("/my/recommendations")])
            .then(([myRevelations, myPurchases, myRecommendations]) => {
                if (!active) return;
                setRevelations(myRevelations);
                setPurchases(myPurchases);
                setRecommendations(myRecommendations);
            })
            .catch((requestError) => { if (active) setError(requestError.message); })
            .finally(() => { if (active) setLoading(false); });
        return () => { active = false; };
    }, []);

    const openPiece = async (id) => {
        setOpeningId(id);
        setError("");
        try {
            await api(`/my/revelations/${encodeURIComponent(id)}/open`, { method: "POST" });
            await loadAccount();
        } catch (requestError) {
            setError(requestError.message);
        } finally {
            setOpeningId("");
        }
    };

    if (loading) return <PageLoader />;

    return (
        <main className="page-wrap">
            <SectionHeading
                eyebrow="Your collector's room"
                title={`Welcome, ${user?.name || "collector"}.`}
                description="A private record of the pieces and stories that have found their way to you."
            />
            {user?.is_demo && (
                <section className="demo-wallet" aria-label="Sandbox credits">
                    <div><p className="eyebrow">Demo wallet · no cash value</p><strong>{Number(user.demo_credits || 0).toLocaleString()} sandbox credits</strong></div>
                    <p>These credits are for trying the demo checkout only; they are not money and cannot be withdrawn.</p>
                </section>
            )}
            {error && <div className="notice notice-error" role="alert" data-testid="account-error">{error}</div>}
            {recommendations.length > 0 && (
                <section className="content-section content-section-flush recommendation-section">
                    <div className="split-heading"><div><p className="eyebrow">Because you collected from a previous exhibition</p><h2 className="display-title">You may also be interested in</h2></div></div>
                    <div className="recommendation-grid">
                        {recommendations.map((season) => (
                            <Link className="recommendation-card" key={season.slug} to={`/exhibition/${season.slug}`}>
                                {season.hero_image && <img src={season.hero_image} alt="" />}
                                <span><small>{season.region} · {season.status}</small><strong>{season.title}</strong><span>{season.description}</span><em>{season.reason}</em></span>
                            </Link>
                        ))}
                    </div>
                </section>
            )}
            <section className="content-section content-section-flush">
                <div className="split-heading">
                    <div><p className="eyebrow">Unseal a story</p><h2 className="display-title">Your discoveries</h2></div>
                    <span className="eyebrow">{revelations.length} collected</span>
                </div>
                {revelations.length ? (
                    <div className="artwork-grid">
                        {revelations.map((item) => item.artwork && (
                            <div key={item.id}>
                                <ArtworkCard artwork={item.artwork} />
                                {!item.opened && (
                                    <button
                                        type="button"
                                        className="button button-small reveal-button"
                                        disabled={openingId === item.id}
                                        onClick={() => openPiece(item.id)}
                                        data-testid={`open-revelation-${item.id}`}
                                    >
                                        {openingId === item.id ? "Unsealing..." : "Unseal this piece"}
                                    </button>
                                )}
                            </div>
                        ))}
                    </div>
                ) : (
                    <div className="empty-panel" data-testid="discoveries-empty">
                        <p>Your first discovery is waiting in the <Link to="/exhibition/current">exhibition</Link>.</p>
                    </div>
                )}
            </section>
            <section className="content-section">
                <div className="split-heading">
                    <div><p className="eyebrow">Collected works</p><h2 className="display-title">Your purchases</h2></div>
                    <span className="eyebrow">{purchases.length} works</span>
                </div>
                {purchases.length ? (
                    <div className="artwork-grid">
                        {purchases.map((purchase) => purchase.artwork && <ArtworkCard key={purchase.id} artwork={purchase.artwork} />)}
                    </div>
                ) : (
                    <div className="empty-panel" data-testid="purchases-empty">
                        <p>Your collected works will be kept here.</p>
                    </div>
                )}
            </section>
        </main>
    );
}
