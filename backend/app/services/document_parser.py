import logging
import re

from langchain_core.documents import Document

logger = logging.getLogger(__name__)


class DocumentParser:
    def parse(self, file_path: str) -> list[Document]:
        try:
            from langchain_docling import DoclingLoader
            from docling.chunking import HybridChunker

            loader = DoclingLoader(
                file_path=file_path,
                export_type="doc_chunks",
                chunker=HybridChunker(),
            )
            documents = loader.load()
        except ImportError as exc:
            raise RuntimeError("Docling dependencies are not installed.") from exc

        if not documents:
            raise RuntimeError("Docling extracted no text from the PDF.")

        cleaned: list[Document] = []
        for document in documents:
            metadata = document.metadata or {}
            dl_meta = metadata.get("dl_meta")
            if dl_meta:
                pages = sorted({
                    provenance["page_no"]
                    for item in dl_meta.get("doc_items", [])
                    for provenance in item.get("prov", [])
                    if provenance.get("page_no") is not None
                })
                section = " > ".join(dl_meta.get("headings") or [])
            else:
                pages = metadata.get("pages") or []
                section = metadata.get("section") or ""

            text = re.sub(r"[ \t]+\n", "\n", document.page_content).strip()
            if text:
                cleaned.append(Document(
                    page_content=text,
                    metadata={
                        "source": file_path,
                        "pages": pages,
                        "section": section or "Document",
                    },
                ))

        if not cleaned:
            raise RuntimeError("The PDF contains no usable text.")
        return cleaned
