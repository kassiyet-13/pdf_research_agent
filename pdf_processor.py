import base64
import io
from pathlib import Path

import fitz  # PyMuPDF
from PIL import Image


def pdf_to_base64_images(pdf_bytes: bytes, dpi: int = 150) -> list[dict]:
    """
    Convert each page of a PDF to a base64-encoded PNG image.

    Returns a list of dicts:
        [{"page": 1, "base64": "...", "width": 1240, "height": 1754}, ...]
    """
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    pages = []

    zoom = dpi / 72  # 72 is the default PDF DPI
    matrix = fitz.Matrix(zoom, zoom)

    for page_num in range(len(doc)):
        page = doc[page_num]
        pixmap = page.get_pixmap(matrix=matrix)

        img = Image.frombytes("RGB", [pixmap.width, pixmap.height], pixmap.samples)

        buffer = io.BytesIO()
        img.save(buffer, format="PNG")
        buffer.seek(0)

        encoded = base64.b64encode(buffer.read()).decode("utf-8")

        pages.append({
            "page": page_num + 1,
            "base64": encoded,
            "width": pixmap.width,
            "height": pixmap.height,
        })

    doc.close()
    return pages


def get_pdf_info(pdf_bytes: bytes) -> dict:
    """Return basic metadata about the PDF."""
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    info = {
        "page_count": len(doc),
        "metadata": doc.metadata,
    }
    doc.close()
    return info
