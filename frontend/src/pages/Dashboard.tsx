import { motion } from "framer-motion";
import { Clock3, FileText, Trash2 } from "lucide-react";
import { UploadZone } from "../components/upload/UploadZone";
import { api } from "../services/api";
import type { Paper } from "../types/paper";

interface Props {
  papers: Paper[];
  loading: boolean;
  refresh: () => Promise<void>;
  onOpen: (paper: Paper) => void;
}

export function Dashboard({ papers, loading, refresh, onOpen }: Props) {
  const remove = async (paper: Paper) => {
    await api.deletePaper(paper.id);
    await refresh();
  };

  return (
    <main className="content">
      <motion.header initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} className="page-header">
        <div>
          <p className="eyebrow">AI research workspace</p>
          <h1>Good to see you.</h1>
          <p>Turn research papers into clear answers, structured insights, and relevant discoveries.</p>
        </div>
      </motion.header>
      <UploadZone onUploaded={(paper) => {
        void refresh();
        onOpen(paper);
      }} />
      <section className="recent-section">
        <div className="section-heading">
          <div><h2>Recent papers</h2><p>{papers.length} document{papers.length === 1 ? "" : "s"} in your library</p></div>
        </div>
        {loading ? (
          <div className="paper-grid">{[1, 2, 3].map((item) => <div className="paper-card skeleton" key={item} />)}</div>
        ) : papers.length === 0 ? (
          <div className="empty-state"><FileText size={28} /><h3>No papers yet</h3><p>Upload your first PDF to begin.</p></div>
        ) : (
          <div className="paper-grid">
            {papers.map((paper, index) => (
              <motion.article
                className="paper-card"
                key={paper.id}
                initial={{ opacity: 0, y: 12 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: index * 0.05 }}
                onClick={() => onOpen(paper)}
              >
                <div className="paper-icon"><FileText size={20} /></div>
                <div className="paper-card-main">
                  <h3>{paper.title || paper.filename}</h3>
                  <p><Clock3 size={13} /> {new Date(paper.created_at).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}</p>
                </div>
                <span className={`status ${paper.status}`}>{paper.status}</span>
                <button className="icon-button" aria-label={`Delete ${paper.filename}`} onClick={(event) => { event.stopPropagation(); void remove(paper); }}>
                  <Trash2 size={15} />
                </button>
              </motion.article>
            ))}
          </div>
        )}
      </section>
    </main>
  );
}
