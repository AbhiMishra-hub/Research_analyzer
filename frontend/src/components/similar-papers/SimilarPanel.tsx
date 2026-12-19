import { useEffect, useState } from "react";
import { AlertCircle, ExternalLink, RefreshCw } from "lucide-react";
import { api } from "../../services/api";
import type { SimilarPaper } from "../../types/similar";

export function SimilarPanel({ paperId }: { paperId: string }) {
  const [papers, setPapers] = useState<SimilarPaper[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const load = async (refresh = false) => {
    setLoading(true);
    setError("");
    try {
      const result = await api.similar(paperId, 8, refresh);
      setPapers(result.similar);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to load similar papers");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { void load(); }, [paperId]);
  return (
    <section>
      <div className="panel-toolbar"><div><h2>Related research</h2><p>Recommendations from Semantic Scholar</p></div><button className="text-button" onClick={() => void load(true)}><RefreshCw size={14} /> Refresh</button></div>
      {loading && <div className="similar-grid">{[1,2,3,4].map((item) => <div className="similar-card skeleton" key={item} />)}</div>}
      {!loading && error && <div className="error-state"><AlertCircle size={24} /><p>{error}</p><button onClick={() => void load(true)}>Try again</button></div>}
      {!loading && !error && papers.length === 0 && <div className="empty-state"><p>No recommendations found.</p></div>}
      {!loading && !error && papers.length > 0 && (
        <div className="similar-grid">
          {papers.map((paper) => (
            <article className="similar-card" key={paper.paperId}>
              <div className="similar-card-meta"><span>{paper.year || "Year unavailable"}</span>{paper.similarity !== null && paper.similarity !== undefined && <span>{Math.round(paper.similarity * 100)}% match</span>}</div>
              <h3>{paper.title}</h3>
              <p className="authors">{paper.authors.join(", ") || "Authors unavailable"}</p>
              <p className="abstract-preview">{paper.abstract || "Abstract unavailable."}</p>
              <div className="similar-card-footer"><span>{paper.citations ?? 0} citations</span>{paper.url && <a href={paper.url} target="_blank" rel="noreferrer">View paper <ExternalLink size={13} /></a>}</div>
            </article>
          ))}
        </div>
      )}
    </section>
  );
}
