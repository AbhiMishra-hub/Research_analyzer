import { useEffect, useState } from "react";
import { ArrowLeft, FileText } from "lucide-react";
import { motion } from "framer-motion";
import type { Paper } from "../types/paper";
import { api } from "../services/api";
import { ChatPanel } from "../components/chat/ChatPanel";
import { AnalysisPanel } from "../components/analysis/AnalysisPanel";
import { SimilarPanel } from "../components/similar-papers/SimilarPanel";

type Tab = "overview" | "chat" | "analysis" | "similar";

export function PaperWorkspace({ paper, onBack }: { paper: Paper; onBack: () => void }) {
  const [tab, setTab] = useState<Tab>("overview");
  const [livePaper, setLivePaper] = useState(paper);

  useEffect(() => {
    if (paper.status === "completed" || paper.status === "failed") return;
    const timer = window.setInterval(async () => {
      try {
        const updated = await api.getPaper(paper.id);
        setLivePaper(updated);
        if (updated.status === "completed" || updated.status === "failed") window.clearInterval(timer);
      } catch {
        window.clearInterval(timer);
      }
    }, 2000);
    return () => window.clearInterval(timer);
  }, [paper.id, paper.status]);

  return (
    <main className="content workspace">
      <button className="back-button" onClick={onBack}><ArrowLeft size={16} /> Back to dashboard</button>
      <header className="workspace-header">
        <div className="workspace-icon"><FileText size={24} /></div>
        <div><p className="eyebrow">Research workspace</p><h1>{livePaper.title || livePaper.filename}</h1><p>{livePaper.filename}</p></div>
        <span className={`status ${livePaper.status}`}>{livePaper.status}</span>
      </header>
      {livePaper.status !== "completed" ? (
        <div className="processing-state">
          <div className="processing-orbit"><FileText size={22} /></div>
          <h2>{livePaper.status === "failed" ? "Processing failed" : "Analyzing your paper"}</h2>
          <p>{livePaper.status === "failed" ? livePaper.error : "Extracting sections, creating embeddings, and preparing the research workspace..."}</p>
        </div>
      ) : (
        <>
          <nav className="tabs">
            {(["overview", "chat", "analysis", "similar"] as Tab[]).map((item) => (
              <button className={tab === item ? "active" : ""} key={item} onClick={() => setTab(item)}>
                {item === "chat" ? "Ask Research Paper" : item[0].toUpperCase() + item.slice(1)}
              </button>
            ))}
          </nav>
          <motion.div key={tab} initial={{ opacity: 0, y: 5 }} animate={{ opacity: 1, y: 0 }}>
            {tab === "overview" && (
              <div className="overview-grid">
                <article className="overview-card wide"><h3>Abstract</h3><p>{livePaper.abstract || "Abstract not available."}</p></article>
                <article className="overview-card wide"><h3>Document details</h3><p>The structured analysis is available in the Paper Analysis tab.</p></article>
              </div>
            )}
            {tab === "chat" && <ChatPanel paperId={livePaper.id} />}
            {tab === "analysis" && <AnalysisPanel paperId={livePaper.id} />}
            {tab === "similar" && <SimilarPanel paperId={livePaper.id} />}
          </motion.div>
        </>
      )}
    </main>
  );
}
