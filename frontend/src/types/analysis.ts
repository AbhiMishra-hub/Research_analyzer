export interface AnalysisField {
  found: boolean;
  value: string;
  pages: number[];
}

export interface PaperAnalysis {
  abstract: AnalysisField;
  research_problem: AnalysisField;
  research_objectives: AnalysisField;
  methodology: AnalysisField;
  dataset: AnalysisField;
  key_contributions: AnalysisField;
  experimental_results: AnalysisField;
  limitations: AnalysisField;
  conclusion: AnalysisField;
}
