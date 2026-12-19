export interface SimilarPaper {
  paperId: string;
  title: string;
  abstract: string;
  year?: number;
  authors: string[];
  citations?: number;
  url?: string;
  similarity?: number;
}
