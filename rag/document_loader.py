"""Local document ingestion with source metadata."""
from pathlib import Path
from rag.schemas import Document

def load_text_document(path: str | Path, *, document_id: str | None = None, metadata: dict | None = None) -> Document:
    source = Path(path)
    if source.suffix.lower() not in {".txt", ".md", ".markdown"}:
        raise ValueError("Supported text formats are .txt, .md, and .markdown.")
    text = source.read_text(encoding="utf-8").strip()
    if not text:
        raise ValueError(f"Document is empty: {source.name}")
    details = dict(metadata or {})
    details.setdefault("title", source.stem.replace("_", " "))
    details.setdefault("source_file", source.name)
    details.setdefault("document_type", "local_text")
    details.setdefault("verification_status", "unverified")
    return Document(document_id or source.stem, text, details)

def load_pdf_document(path: str | Path, *, document_id: str | None = None, metadata: dict | None = None) -> list[Document]:
    try:
        import fitz
    except ImportError as exc:
        raise RuntimeError("PDF ingestion requires PyMuPDF. Install requirements-rag.txt.") from exc
    source = Path(path)
    base_id = document_id or source.stem
    details = dict(metadata or {})
    details.setdefault("title", source.stem.replace("_", " "))
    details.setdefault("source_file", source.name)
    details.setdefault("document_type", "pdf")
    details.setdefault("verification_status", "unverified")
    documents = []
    with fitz.open(source) as pdf:
        for page_number, page in enumerate(pdf, start=1):
            page_text = page.get_text("text").strip()
            if page_text:
                page_metadata = dict(details)
                page_metadata["page_number"] = page_number
                documents.append(Document(f"{base_id}-page-{page_number}", page_text, page_metadata))
    if not documents:
        raise ValueError(f"No extractable text found in PDF: {source.name}")
    return documents
