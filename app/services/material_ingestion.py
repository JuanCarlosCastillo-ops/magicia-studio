from __future__ import annotations

import io
from dataclasses import dataclass
from pathlib import Path

MAX_EXTRACTED_CHARS = 48_000
SUPPORTED_EXTENSIONS = {".txt", ".md", ".csv", ".pdf", ".docx"}


@dataclass(frozen=True)
class ExtractionResult:
    filename: str
    content_type: str
    text: str
    status: str
    warning: str = ""


def _decode_text(raw: bytes) -> str:
    for enc in ("utf-8", "latin-1", "cp1252"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", errors="ignore")


def _normalize(text: str) -> str:
    lines = [line.strip() for line in text.replace("\x00", " ").splitlines()]
    cleaned = "\n".join(line for line in lines if line)
    while "\n\n\n" in cleaned:
        cleaned = cleaned.replace("\n\n\n", "\n\n")
    return cleaned[:MAX_EXTRACTED_CHARS]


def extract_material(filename: str, content_type: str, raw: bytes) -> ExtractionResult:
    name = filename or "material_sin_nombre"
    ext = Path(name).suffix.lower()
    try:
        if ext in {".txt", ".md", ".csv"} or content_type.startswith("text/"):
            text = _normalize(_decode_text(raw))
            return ExtractionResult(name, content_type, text, "extracted" if text else "empty")

        if ext == ".pdf":
            try:
                from pypdf import PdfReader
            except Exception as exc:  # pragma: no cover
                return ExtractionResult(name, content_type, "", "unsupported", f"pypdf no disponible: {exc}")
            reader = PdfReader(io.BytesIO(raw))
            pages = []
            for page in reader.pages[:80]:
                pages.append(page.extract_text() or "")
            text = _normalize("\n".join(pages))
            return ExtractionResult(name, content_type, text, "extracted" if text else "empty")

        if ext == ".docx":
            try:
                from docx import Document
            except Exception as exc:  # pragma: no cover
                return ExtractionResult(name, content_type, "", "unsupported", f"python-docx no disponible: {exc}")
            doc = Document(io.BytesIO(raw))
            text = _normalize("\n".join(p.text for p in doc.paragraphs))
            return ExtractionResult(name, content_type, text, "extracted" if text else "empty")

        return ExtractionResult(name, content_type, "", "unsupported", f"Extensión no soportada: {ext or 'sin extensión'}")
    except Exception as exc:  # pragma: no cover
        return ExtractionResult(name, content_type, "", "failed", str(exc))


def build_source_context(sources: list[dict]) -> str:
    if not sources:
        return ""
    parts = ["MATERIAL DE APOYO CARGADO POR EL DOCENTE:"]
    for src in sources:
        text = (src.get("extracted_text") or "").strip()
        if not text:
            continue
        filename = src.get("filename", "material")
        parts.append(f"\n--- Fuente: {filename} ---\n{text[:12000]}")
    return "\n".join(parts).strip()
