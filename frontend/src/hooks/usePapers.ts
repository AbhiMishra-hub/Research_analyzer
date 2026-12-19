import { useCallback, useEffect, useState } from "react";
import { api } from "../services/api";
import type { Paper } from "../types/paper";

export function usePapers() {
  const [papers, setPapers] = useState<Paper[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const refresh = useCallback(async () => {
    try {
      setError("");
      setPapers(await api.listPapers());
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to load papers");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void refresh();
  }, [refresh]);

  return { papers, loading, error, refresh };
}
