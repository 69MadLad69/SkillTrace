from __future__ import annotations

import io

from .limits import clamp_material


class UnsupportedFile(Exception): ...


def extract_text(filename: str, data: bytes) -> str:
    name = (filename or "").lower()
    try:
        if name.endswith(".txt") or name.endswith(".md"):
            text = data.decode("utf-8", errors="replace")
        elif name.endswith(".pdf"):
            text = _from_pdf(data)
        elif name.endswith(".docx"):
            text = _from_docx(data)
        else:
            raise UnsupportedFile(f"Непідтримуваний тип файлу: {filename}")
    except UnsupportedFile:
        raise
    except Exception as e:
        raise UnsupportedFile(f"Не вдалося прочитати файл: {e}")
    return clamp_material(text)


def _from_pdf(data: bytes) -> str:
    from pypdf import PdfReader
    reader = PdfReader(io.BytesIO(data))
    pages = []
    for page in reader.pages:
        pages.append(page.extract_text() or "")
    return "\n\n".join(pages).strip()


def _from_docx(data: bytes) -> str:
    import docx
    doc = docx.Document(io.BytesIO(data))
    return "\n".join(p.text for p in doc.paragraphs).strip()
