import re
from pathlib import Path

from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnableLambda, RunnableParallel, RunnablePassthrough

from app.schemas.chat import ChatResponse, SourceResponse
from app.services.llm_service import LLMService
from app.services.vector_store_service import VectorStoreService


RAG_PROMPT = PromptTemplate(
    input_variables=["context", "question"],
    template="""You are a research assistant.
Answer only using the provided context from the uploaded paper.
If the context is insufficient, return exactly: "Not stated in the paper."
Include evidence page references where available, for example (p.3).

Context:
{context}

Question: {question}
""",
)


class RAGService:
    def __init__(self, vector_store_service: VectorStoreService, llm_service: LLMService) -> None:
        self.vector_store_service = vector_store_service
        self.llm_service = llm_service

    def ask(self, vector_path: str, question: str) -> ChatResponse:
        vector_store = self.vector_store_service.load(Path(vector_path))
        retrieval_chain = RunnableParallel({
            "documents": RunnableLambda(
                lambda user_question: self.vector_store_service.search(
                    vector_store,
                    user_question,
                    k=7,
                )
            ),
            "question": RunnablePassthrough(),
        })
        context_chain = RunnableLambda(lambda values: {
            **values,
            "context": self._format_context(values["documents"]),
        })
        answer_chain = RunnableParallel({
            "answer": (
                RunnableParallel({
                    "context": RunnableLambda(lambda values: values["context"]),
                    "question": RunnableLambda(lambda values: values["question"]),
                })
                | RAG_PROMPT
                | self.llm_service.create()
                | StrOutputParser()
            ),
            "documents": RunnableLambda(lambda values: values["documents"]),
        })
        result = (retrieval_chain | context_chain | answer_chain).invoke(question)
        documents = result["documents"]
        answer = result["answer"].strip()

        shown_pages = {
            page
            for document in documents
            for page in document.metadata.get("pages", [])
        }
        for cited in re.findall(r"\bp{1,2}\.\s*(\d+)", answer, flags=re.I):
            page = int(cited)
            if page not in shown_pages:
                answer = re.sub(rf"\s*\(p{{1,2}}\.\s*{page}\)", "", answer)

        sources = []
        for document in documents:
            pages = document.metadata.get("pages") or []
            sources.append(SourceResponse(
                page=pages[0] if pages else None,
                section=document.metadata.get("section") or "Document",
                snippet=document.page_content[:500],
            ))
        return ChatResponse(answer=answer, sources=sources)

    @staticmethod
    def _format_context(documents: list[Document]) -> str:
        return "\n\n---\n\n".join(
            f"[Section: {d.metadata.get('section', 'Document')} | Pages: {', '.join(map(str, d.metadata.get('pages', [])))}]\n{d.page_content}"
            for d in documents
        )
