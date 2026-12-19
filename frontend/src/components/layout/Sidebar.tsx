import { FileText, LayoutDashboard, Library } from "lucide-react";

export function Sidebar({ onHome }: { onHome: () => void }) {
  return (
    <aside className="sidebar">
      <button className="brand" onClick={onHome} aria-label="ResearchLens home">
        <span className="brand-mark"><FileText size={18} /></span>
        <span>ResearchLens</span>
      </button>
      <nav>
        <button className="nav-item active" onClick={onHome}><LayoutDashboard size={18} /> Dashboard</button>
        <button className="nav-item" onClick={onHome}><Library size={18} /> Library</button>
      </nav>
    </aside>
  );
}
