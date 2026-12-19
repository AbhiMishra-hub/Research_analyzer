import { useState } from "react";
import { Sidebar } from "../components/layout/Sidebar";
import { Dashboard } from "../pages/Dashboard";
import { PaperWorkspace } from "../pages/PaperWorkspace";
import { usePapers } from "../hooks/usePapers";
import type { Paper } from "../types/paper";

export default function App() {
  const { papers, loading, refresh } = usePapers();
  const [selected, setSelected] = useState<Paper>();

  return (
    <div className="app-shell">
      <Sidebar onHome={() => setSelected(undefined)} />
      {selected ? (
        <PaperWorkspace paper={selected} onBack={() => setSelected(undefined)} />
      ) : (
        <Dashboard papers={papers} loading={loading} refresh={refresh} onOpen={setSelected} />
      )}
    </div>
  );
}
