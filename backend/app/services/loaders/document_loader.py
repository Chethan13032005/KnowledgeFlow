from pathlib import Path
import time
import fitz
from docx import Document
from pptx import Presentation

from app.config import get_settings


SUPPORTED_DOCUMENT_EXTENSIONS = {".pdf", ".txt", ".md", ".docx", ".pptx"}


def _page_has_visuals(page: fitz.Page) -> bool:
    """Return True if page contains meaningful images (>150x150px) or tables."""
    try:
        for img in page.get_images(full=True):
            xref = img[0]
            for rect in page.get_image_rects(xref):
                if rect.width > 150 and rect.height > 150:
                    return True
    except Exception:
        pass

    try:
        tables = page.find_tables()
        if tables and len(tables.tables) > 0:
            return True
    except Exception:
        pass

    return False


def load_pdf(path: str) -> str:
    parts: list[str] = []
    settings = get_settings()
    has_gemini = bool((settings.gemini_api_key or "").strip())
    visual_pages_used = 0
    max_visual_pages = max(0, settings.max_visual_pdf_pages)

    with fitz.open(path) as doc:
        for page_number, page in enumerate(doc, start=1):
            text = page.get_text("text")
            enriched = None

            if has_gemini and visual_pages_used < max_visual_pages and _page_has_visuals(page):
                try:
                    from app.services.gemini_helper import extract_pdf_page_visual

                    pix = page.get_pixmap(dpi=150)
                    enriched = extract_pdf_page_visual(pix.tobytes("png"), page_number)
                    visual_pages_used += 1
                    time.sleep(0.5)
                except Exception:
                    enriched = None

            page_content = enriched if enriched else text
            if page_content and page_content.strip():
                parts.append(f"\n[Page {page_number}]\n{page_content}")
    return "\n".join(parts)


def load_txt(path: str) -> str:
    return Path(path).read_text(encoding="utf-8", errors="ignore")


def load_docx(path: str) -> str:
    doc = Document(path)
    settings = get_settings()
    has_gemini = bool((settings.gemini_api_key or "").strip())
    max_visuals = max(0, settings.max_visual_pdf_pages)
    visuals_used = 0

    parts = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
    for table in doc.tables:
        rows = []
        for row in table.rows:
            cells = [" ".join(c.text.split()) for c in row.cells]
            rows.append("| " + " | ".join(cells) + " |")
        if rows:
            if len(rows) > 1:
                sep = "| " + " | ".join(["---"] * len(table.rows[0].cells)) + " |"
                rows.insert(1, sep)
            parts.append("\n" + "\n".join(rows))

    if has_gemini and max_visuals > 0:
        for rel in doc.part.rels.values():
            if visuals_used >= max_visuals:
                break
            if "image" in rel.reltype and hasattr(rel, "target_part"):
                try:
                    from app.services.gemini_helper import extract_image_visual

                    img_bytes = rel.target_part.blob
                    if len(img_bytes) < 4096:
                        continue
                    mime = getattr(rel.target_part, "content_type", "image/png")
                    desc = extract_image_visual(img_bytes, mime, f"DOCX image {visuals_used + 1}")
                    if desc:
                        parts.append(f"\n[Embedded Image {visuals_used + 1}]\n{desc}")
                        visuals_used += 1
                        time.sleep(0.5)
                except Exception:
                    continue

    return "\n".join(parts)


def load_pptx(path: str) -> str:
    prs = Presentation(path)
    settings = get_settings()
    has_gemini = bool((settings.gemini_api_key or "").strip())
    max_visuals = max(0, settings.max_visual_pdf_pages)
    visuals_used = 0
    slides: list[str] = []

    for idx, slide in enumerate(prs.slides, start=1):
        texts: list[str] = []
        for shape in slide.shapes:
            if hasattr(shape, "text") and shape.text.strip():
                texts.append(shape.text.strip())
            if getattr(shape, "has_table", False):
                rows = []
                for row in shape.table.rows:
                    cells = [" ".join(c.text.split()) for c in row.cells]
                    rows.append("| " + " | ".join(cells) + " |")
                if rows:
                    if len(rows) > 1:
                        sep = "| " + " | ".join(["---"] * len(shape.table.rows[0].cells)) + " |"
                        rows.insert(1, sep)
                    texts.append("\n".join(rows))
            if has_gemini and visuals_used < max_visuals and hasattr(shape, "image"):
                try:
                    from app.services.gemini_helper import extract_image_visual

                    img = shape.image
                    if len(img.blob) >= 4096:
                        desc = extract_image_visual(img.blob, img.content_type, f"PPTX slide {idx} image")
                        if desc:
                            texts.append(f"[Slide Image]\n{desc}")
                            visuals_used += 1
                            time.sleep(0.5)
                except Exception:
                    continue
        if texts:
            slides.append(f"\n[Slide {idx}]\n" + "\n".join(texts))
    return "\n".join(slides)


def load_document(path: str, filename: str | None = None) -> str:
    ext = Path(filename or path).suffix.lower()
    if ext == ".pdf":
        return load_pdf(path)
    if ext in {".txt", ".md"}:
        return load_txt(path)
    if ext == ".docx":
        return load_docx(path)
    if ext == ".pptx":
        return load_pptx(path)
    raise ValueError(f"Unsupported document type: {ext}")


def load_document_text(path: str, filename: str | None = None) -> str:
    return load_document(path, filename)