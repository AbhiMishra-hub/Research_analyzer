from pydantic import BaseModel


class AnalysisField(BaseModel):
    found: bool
    value: str
    pages: list[int] = []


class PaperAnalysisResponse(BaseModel):
    abstract: AnalysisField
    research_problem: AnalysisField
    research_objectives: AnalysisField
    methodology: AnalysisField
    dataset: AnalysisField
    key_contributions: AnalysisField
    experimental_results: AnalysisField
    limitations: AnalysisField
    conclusion: AnalysisField
