import re

from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate

from app.schemas.analysis import AnalysisField, PaperAnalysisResponse
from app.services.llm_service import LLMService
from app.services.vector_store_service import VectorStoreService


FIELD_SPECS = {
    "research_problem": ("What problem does this paper address and why does it matter?", ["introduction", "motivation", "background"]),
    "research_objectives": ("What are the explicit research objectives or goals?", ["objective", "introduction", "motivation"]),
    "methodology": ("Explain the proposed methodology and experimental approach.", ["method", "approach", "architecture", "implementation"]),
    "dataset": ("Which datasets are used, including size, splits, and preprocessing details?", ["dataset", "experiment", "setup", "implementation"]),
    "key_contributions": ("What are the main novel contributions of this paper?", ["contribution", "introduction", "conclusion"]),
    "experimental_results": ("What are the main quantitative results and comparisons?", ["result", "experiment", "ablation", "comparison"]),
    "limitations": ("What limitations, weaknesses, or threats to validity are stated?", ["limitation", "discussion", "future", "conclusion"]),
    "conclusion": ("What conclusion does the paper draw?", ["conclusion", "discussion"]),
}

NOT_STATED = "Not stated in the paper."
PROMPT = PromptTemplate(
    input_variables=["context", "question"],
    template="""Answer only from the provided paper context.
If the information is absent, return exactly: "Not stated in the paper."
Keep the answer factual and concise. Include pages only as evidence already shown in context.

Context:
{context}

Question: {question}
""",
)


class PaperAnalysisService:
    def __init__(self, vector_store_service: VectorStoreService, llm_service: LLMService) -> None:
        self.vector_store_service = vector_store_service
        self.llm_service = llm_service

    def analyze(self, vector_path: str, chunks: list[Document]) -> PaperAnalysisResponse:
        vector_store = self.vector_store_service.load(__import__("pathlib").Path(vector_path))
        abstract = self._extract_abstract(chunks)
        values: dict[str, AnalysisField] = {"abstract": abstract}
        for name, (question, sections) in FIELD_SPECS.items():
            relevant = self.vector_store_service.search(
                vector_store,
                question,
                k=7,
                sections=sections,
            )
            context = self._format_context(relevant)
            answer = (PROMPT | self.llm_service.create() | StrOutputParser()).invoke({
                "context": context,
                "question": question,
            }).strip()
            shown = {
                page for document in relevant
                for page in document.metadata.get("pages", [])
            }
            if answer.lower().startswith(NOT_STATED.lower()):
                values[name] = AnalysisField(found=False, value=NOT_STATED, pages=[])
                continue
            cited = {
                int(page) for page in re.findall(r"\bp{1,2}\.\s*(\d+)", answer, flags=re.I)
            }
            values[name] = AnalysisField(
                found=True,
                value=answer,
                pages=sorted(cited & shown),
            )
        return PaperAnalysisResponse(**values)

    @staticmethod
    def _extract_abstract(chunks: list[Document]) -> AnalysisField:
        text = "\n".join(chunk.page_content for chunk in chunks[:10])
        match = re.search(r"(?is)\babstract\b\s*[-:.]*\s*(.+?)(?:\bindex terms\b|\bkeywords?\b|\n\s*(?:I|1)\.?\s+introduction)", text)
        if not match:
            first = chunks[0].page_content[:1800] if chunks else ""
            return AnalysisField(found=bool(first), value=first if first else "Abstract not found", pages=chunks[0].metadata.get("pages", []) if chunks else [])
        value = match.group(1).strip()
        start = match.start(1)
        pages: list[int] = []
        offset = 0
        for chunk in chunks[:10]:
            end = offset + len(chunk.page_content)
            if offset < start + len(value) and end > start:
                pages.extend(chunk.metadata.get("pages", []))
            offset = end + 1
        return AnalysisField(found=bool(value), value=value[:4000], pages=sorted(set(pages)))

    @staticmethod
    def _format_context(documents: list[Document]) -> str:
        return "\n\n---\n\n".join(
            f"[Section: {d.metadata.get('section', 'Document')} | Pages: {', '.join(map(str, d.metadata.get('pages', [])))}]\n{d.page_content}"
            for d in documents
        )
