import { useEffect, useState } from "react";
import { AlertCircle, RefreshCw } from "lucide-react";
import { api } from "../../services/api";
import type { PaperAnalysis, AnalysisField } from "../../types/analysis";

const labels: Record<keyof PaperAnalysis, string> = {
  abstract: "Abstract",
  research_problem: "Research problem",
  research_objectives: "Research objectives",
  methodology: "Methodology",
  dataset: "Dataset",
  key_contributions: "Key contributions",
  experimental_results: "Experimental results",
  limitations: "Limitations",
  conclusion: "Conclusion",
};

export function AnalysisPanel({ paperId }: { paperId: string }) {
  const [analysis, setAnalysis] = useState<PaperAnalysis>();
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const load = async () => {
    setLoading(true);
    setError("");
    try {
      setAnalysis(await api.analyze(paperId));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to analyze paper");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { void load(); }, [paperId]);
  if (loading) return <div className="analysis-grid">{[1,2,3,4,5,6].map((item) => <div className="analysis-card skeleton" key={item} />)}</div>;
  if (error) return <div className="error-state"><AlertCircle size={24} /><p>{error}</p><button onClick={() => void load()}><RefreshCw size={15} /> Try again</button></div>;

  return (
    <div className="analysis-grid">
      {analysis && (Object.keys(labels) as Array<keyof PaperAnalysis>).map((key) => {
        const field: AnalysisField = analysis[key];
        return (
          <article className="analysis-card" key={key}>
            <div className="analysis-card-heading"><h3>{labels[key]}</h3>{field.pages.length > 0 && <span>{field.pages.map((page) => `p. ${page}`).join(", ")}</span>}</div>
            <p>{field.value}</p>
          </article>
        );
      })}
    </div>
  );
}
