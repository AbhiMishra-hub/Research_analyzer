export interface Source {
  page?: number;
  section?: string;
  snippet: string;
}

export interface ChatResponse {
  answer: string;
  sources: Source[];
}
