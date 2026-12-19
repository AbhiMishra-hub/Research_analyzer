import type { Paper } from "../types/paper";
import type { ChatResponse } from "../types/chat";
import type { PaperAnalysis } from "../types/analysis";
import type { SimilarPaper } from "../types/similar";

// In development, use Vite's same-origin proxy. This avoids browser CORS and
// localhost/127.0.0.1 mismatches while keeping production configurable.
const BASE_URL = (import.meta.env.VITE_API_BASE_URL || "").replace(/\/$/, "");

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${BASE_URL}${path}`, options);
  if (!response.ok) {
    let detail = `Request failed (${response.status})`;
    try {
      const body = await response.json();
      detail = body.detail || detail;
    } catch {
      // Keep the status-based fallback.
    }
    throw new Error(detail);
  }
  return response.json();
}

export const api = {
  health: () => request<{ status: string; ollama_available: boolean }>("/api/v1/health"),
  listPapers: () => request<Paper[]>("/api/v1/papers"),
  getPaper: (id: string) => request<Paper>(`/api/v1/papers/${id}`),
  getStatus: (id: string) => request<{ paper_id: string; status: string; error?: string }>(`/api/v1/papers/${id}/status`),
  deletePaper: (id: string) => request<{ deleted: boolean }>(`/api/v1/papers/${id}`, { method: "DELETE" }),
  uploadPaper: (file: File, onProgress?: (progress: number) => void) =>
    new Promise<Paper>((resolve, reject) => {
      const xhr = new XMLHttpRequest();
      const form = new FormData();
      form.append("file", file);
      xhr.open("POST", `${BASE_URL}/api/v1/papers/upload`);
      xhr.upload.onprogress = (event) => {
        if (event.lengthComputable) onProgress?.(Math.round((event.loaded / event.total) * 100));
      };
      xhr.onload = () => {
        if (xhr.status >= 200 && xhr.status < 300) {
          try {
            resolve(JSON.parse(xhr.responseText));
          } catch {
            reject(new Error("The server returned an invalid upload response"));
          }
        } else {
          try {
            reject(new Error(JSON.parse(xhr.responseText).detail || "Upload failed"));
          } catch {
            reject(new Error("Upload failed"));
          }
        }
      };
      xhr.onerror = () => reject(new Error("Unable to reach the server"));
      xhr.ontimeout = () => reject(new Error("The upload timed out. Check that the backend is running and try again."));
      xhr.timeout = 120_000;
      xhr.send(form);
    }),
  chat: (id: string, question: string) =>
    request<ChatResponse>(`/api/v1/papers/${id}/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question }),
    }),
  analyze: (id: string) =>
    request<PaperAnalysis>(`/api/v1/papers/${id}/analyze`, { method: "POST" }),
  similar: (id: string, topN = 5, refresh = false) =>
    request<{ seeds: SimilarPaper[]; similar: SimilarPaper[] }>(
      `/api/v1/papers/${id}/similar?top_n=${topN}&refresh=${refresh}`,
    ),
};
