export type PaperStatus = "uploading" | "processing" | "completed" | "failed";

export interface Paper {
  id: string;
  filename: string;
  title?: string;
  abstract?: string;
  status: PaperStatus;
  error?: string;
  created_at: string;
  updated_at: string;
}
