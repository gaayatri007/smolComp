import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import PageLoader from "@/components/PageLoader";
import SectionHeading from "@/components/SectionHeading";
import { useAuth } from "@/context/AuthContext";
import { api } from "@/lib/api";

export default function Newsletters() {
    const { user, loading: authLoading } = useAuth();
    const [newsletters, setNewsletters] = useState([]);
    const [drafts, setDrafts] = useState({});
    const [postDraft, setPostDraft] = useState({ title: "", body: "" });
    const [editing, setEditing] = useState("");
    const [editDraft, setEditDraft] = useState({ title: "", body: "" });
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");
    const [busy, setBusy] = useState("");

    useEffect(() => {
        if (authLoading) return undefined;
        if (!user || user === false) {
            setLoading(false);
            return undefined;
        }
        let active = true;
        const loadPosts = async () => {
            try {
                const result = await api("/newsletters");
                if (active) setNewsletters(result);
            } catch (requestError) {
                if (active) setError(requestError.message);
            } finally {
                if (active) setLoading(false);
            }
        };
        loadPosts();
        const timer = window.setInterval(loadPosts, 10000);
        return () => {
            active = false;
            window.clearInterval(timer);
        };
    }, [user, authLoading]);

    const createPost = async (event) => {
        event.preventDefault();
        setBusy("post");
        setError("");
        try {
            const post = await api("/newsletters", {
                method: "POST",
                body: JSON.stringify(postDraft),
            });
            setNewsletters((current) => [post, ...current]);
            setPostDraft({ title: "", body: "" });
        } catch (requestError) {
            setError(requestError.message);
        } finally {
            setBusy("");
        }
    };

    const saveEdit = async (event, newsletter) => {
        event.preventDefault();
        setBusy(newsletter.id);
        setError("");
        try {
            const updated = await api(`/newsletters/${encodeURIComponent(newsletter.id)}`, {
                method: "PATCH",
                body: JSON.stringify(editDraft),
            });
            setNewsletters((current) => current.map((item) => item.id === newsletter.id ? { ...item, ...updated } : item));
            setEditing("");
        } catch (requestError) {
            setError(requestError.message);
        } finally {
            setBusy("");
        }
    };

    const removePost = async (newsletter) => {
        if (!window.confirm(`Remove "${newsletter.title}" and its comments?`)) return;
        setBusy(newsletter.id);
        setError("");
        try {
            await api(`/newsletters/${encodeURIComponent(newsletter.id)}`, { method: "DELETE" });
            setNewsletters((current) => current.filter((item) => item.id !== newsletter.id));
        } catch (requestError) {
            setError(requestError.message);
        } finally {
            setBusy("");
        }
    };

    const addComment = async (event, newsletter) => {
        event.preventDefault();
        const body = (drafts[newsletter.id] || "").trim();
        if (!body) return;
        setBusy(newsletter.id);
        setError("");
        try {
            const comment = await api(`/newsletters/${encodeURIComponent(newsletter.id)}/comments`, {
                method: "POST",
                body: JSON.stringify({ body }),
            });
            setNewsletters((current) => current.map((item) => item.id === newsletter.id
                ? { ...item, comments: [...item.comments, comment] }
                : item));
            setDrafts((current) => ({ ...current, [newsletter.id]: "" }));
        } catch (requestError) {
            setError(requestError.message);
        } finally {
            setBusy("");
        }
    };

    if (authLoading || loading) return <PageLoader />;
    if (!user || user === false) {
        return (
            <main className="page-wrap">
                <SectionHeading eyebrow="Notes from the curator" title="The gallery letter." description="Newsletters and conversations are shared with signed-in collectors and approved makers." />
                <div className="empty-panel"><p>Sign in to read and comment on gallery newsletters.</p><Link className="button" to="/login/customer">Sign in</Link></div>
            </main>
        );
    }

    return (
        <main className="page-wrap">
            <SectionHeading eyebrow="Notes from the gallery" title="The gallery letter." description="Curator newsletters, artist studio notes, collector stories, and conversations from the exhibition." />
            {error && <div className="notice notice-error" role="alert">{error}</div>}
            {["artist", "customer", "curator"].includes(user.role) && (
                <form className="community-post-form" onSubmit={createPost}>
                    <p className="eyebrow">{user.role === "artist" ? "From your studio" : user.role === "curator" ? "From the curator" : "From your collection"}</p>
                    <h2>{user.role === "curator" ? "Write a gallery newsletter" : "Share a gallery post"}</h2>
                    <label>Headline<input value={postDraft.title} maxLength={180} onChange={(event) => setPostDraft((current) => ({ ...current, title: event.target.value }))} required /></label>
                    <label>Your story<textarea value={postDraft.body} maxLength={12000} rows={5} onChange={(event) => setPostDraft((current) => ({ ...current, body: event.target.value }))} required /></label>
                    <button className="button button-small" disabled={busy === "post"}>{busy === "post" ? "Publishing..." : "Publish post"}</button>
                </form>
            )}
            {newsletters.length ? (
                <section className="newsletter-list" aria-label="Published newsletters">
                    {newsletters.map((newsletter) => (
                        <article className="newsletter-card" key={newsletter.id}>
                            <p className="eyebrow">{newsletter.post_type === "artist_story" ? "Artist story" : newsletter.post_type === "collector_note" ? "Collector note" : "Curator newsletter"} · {newsletter.author_name || "The curator"} · {newsletter.created_at ? new Date(newsletter.created_at).toLocaleDateString() : ""}</p>
                            {editing === newsletter.id ? (
                                <form className="community-post-form community-post-edit" onSubmit={(event) => saveEdit(event, newsletter)}>
                                    <label>Headline<input value={editDraft.title} maxLength={180} onChange={(event) => setEditDraft((current) => ({ ...current, title: event.target.value }))} required /></label>
                                    <label>Your story<textarea value={editDraft.body} maxLength={12000} rows={5} onChange={(event) => setEditDraft((current) => ({ ...current, body: event.target.value }))} required /></label>
                                    <div className="community-post-actions">
                                        <button className="button button-small" disabled={busy === newsletter.id}>{busy === newsletter.id ? "Saving..." : "Save changes"}</button>
                                        <button className="button button-small button-quiet" type="button" onClick={() => setEditing("")}>Cancel</button>
                                    </div>
                                </form>
                            ) : (
                                <>
                                    <h2>{newsletter.title}</h2>
                                    <p className="newsletter-body">{newsletter.body}</p>
                                    {(newsletter.is_author || user.role === "admin") && (
                                        <div className="community-post-actions">
                                            <button className="button button-small button-quiet" type="button" onClick={() => {
                                                setEditing(newsletter.id);
                                                setEditDraft({ title: newsletter.title, body: newsletter.body });
                                            }}>Edit post</button>
                                            <button className="button button-small button-quiet" type="button" onClick={() => removePost(newsletter)} disabled={busy === newsletter.id}>Remove post</button>
                                        </div>
                                    )}
                                </>
                            )}
                            <section className="newsletter-comments" aria-label={`Comments on ${newsletter.title}`}>
                                <h3>Gallery conversation <span>{newsletter.comments.length}</span></h3>
                                {newsletter.comments.map((comment) => (
                                    <article className="newsletter-comment" key={comment.id}>
                                        <strong>{comment.author_name}</strong><p>{comment.body}</p>
                                    </article>
                                ))}
                                <form onSubmit={(event) => addComment(event, newsletter)}>
                                    <label htmlFor={`comment-${newsletter.id}`}>Add a comment</label>
                                    <textarea
                                        id={`comment-${newsletter.id}`}
                                        value={drafts[newsletter.id] || ""}
                                        maxLength={2000}
                                        rows={3}
                                        onChange={(event) => setDrafts((current) => ({ ...current, [newsletter.id]: event.target.value }))}
                                        required
                                    />
                                    <button className="button button-small" disabled={busy === newsletter.id || !(drafts[newsletter.id] || "").trim()}>
                                        {busy === newsletter.id ? "Posting..." : "Post comment"}
                                    </button>
                                </form>
                            </section>
                        </article>
                    ))}
                </section>
            ) : <div className="empty-panel"><p>The next gallery letter is being prepared.</p></div>}
        </main>
    );
}
