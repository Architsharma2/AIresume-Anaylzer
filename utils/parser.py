"""Text extraction helpers for PDF and DOCX resumes.

The functions accept Streamlit UploadedFile objects, file-like objects, or bytes.
"""
from io import BytesIO
from pathlib import Path

import pdfplumber
from docx import Document


MAX_FILE_BYTES = 10 * 1024 * 1024  # 10 MB


def _read_bytes(file) -> bytes:
    if isinstance(file, bytes):
        content = file
    elif hasattr(file, "getvalue"):
        content = file.getvalue()
    elif hasattr(file, "read"):
        current_position = None
        try:
            current_position = file.tell()
        except (AttributeError, OSError):
            pass
        content = file.read()
        if current_position is not None:
            try:
                file.seek(current_position)
            except (AttributeError, OSError):
                pass
    else:
        raise ValueError("Unsupported file object.")

    if not content:
        raise ValueError("The uploaded file is empty.")
    if len(content) > MAX_FILE_BYTES:
        raise ValueError("File is larger than the 10 MB upload limit.")
    return content


def extract_text_from_pdf(file) -> str:
    content = _read_bytes(file)
    try:
        with pdfplumber.open(BytesIO(content)) as pdf:
            pages = []
            for page in pdf.pages:
                page_text = page.extract_text() or ""
                if page_text.strip():
                    pages.append(page_text.strip())
        return "\\n".join(pages).strip()
    except Exception as exc:
        raise ValueError("The PDF is damaged, password-protected, or unreadable.") from exc


def extract_text_from_docx(file) -> str:
    content = _read_bytes(file)
    try:
        doc = Document(BytesIO(content))
        blocks = [p.text.strip() for p in doc.paragraphs if p.text.strip()]

        # Include table text because many resumes place contact details or skills in tables.
        for table in doc.tables:
            for row in table.rows:
                cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                if cells:
                    blocks.append(" | ".join(cells))

        return "\\n".join(blocks).strip()
    except Exception as exc:
        raise ValueError("The DOCX file is damaged or unreadable.") from exc


def extract_text(uploaded_file) -> str:
    filename = getattr(uploaded_file, "name", "")
    suffix = Path(filename).suffix.lower()

    if suffix == ".pdf":
        return extract_text_from_pdf(uploaded_file)
    if suffix == ".docx":
        return extract_text_from_docx(uploaded_file)
    raise ValueError("Unsupported file format. Please upload a PDF or DOCX file.")
