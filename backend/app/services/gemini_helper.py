import json
from typing import Any

from app.config import get_settings

PRIMARY_GEMINI_MODEL = "gemini-3.5-flash-lite"
FALLBACK_GEMINI_MODEL = "gemini-2.5-flash-lite"


def _get_gemini_client():
    api_key = (get_settings().gemini_api_key or "").strip().strip("'\"")
    if not api_key:
        return None
    try:
        from google import genai
        return genai.Client(api_key=api_key)
    except Exception:
        return None


def _generate_with_fallback(contents: Any) -> str | None:
    client = _get_gemini_client()
    if client is None:
        return None

    for model_name in (PRIMARY_GEMINI_MODEL, FALLBACK_GEMINI_MODEL):
        try:
            response = client.models.generate_content(model=model_name, contents=contents)
            text = getattr(response, "text", None)
            if text and text.strip():
                return text.strip()
        except Exception as exc:
            msg = str(exc).lower()
            if "429" in msg or "rate" in msg or "quota" in msg or "resource_exhausted" in msg:
                continue
            return None
    return None


def analyze_youtube_video(url: str) -> dict[str, str] | None:
    """
    Use Gemini to generate a concise video summary and visual/slide/chart notes
    from a public YouTube URL. Returns None if GEMINI_API_KEY is unset or on error.
    """
    try:
        from google.genai import types
    except Exception:
        return None

    prompt = (
        "Analyze this YouTube video and return ONLY valid JSON with two string keys:\n"
        '1. "summary": A concise 2-3 sentence overview of what the video covers.\n'
        '2. "visual_notes": Detailed notes on any slides, charts, diagrams, code on screen, '
        "and structured topic takeaways that spoken captions alone might miss."
    )
    contents = [
        types.Part.from_uri(file_uri=url, mime_type="video/*"),
        prompt,
    ]
    raw = _generate_with_fallback(contents)
    if not raw:
        return None

    try:
        start, end = raw.find("{"), raw.rfind("}") + 1
        if start != -1 and end > start:
            parsed = json.loads(raw[start:end])
            summary = str(parsed.get("summary", "")).strip()
            visual_notes = str(parsed.get("visual_notes", "")).strip()
            if summary or visual_notes:
                return {"summary": summary, "visual_notes": visual_notes}
    except Exception:
        pass

    return {"summary": raw[:350], "visual_notes": raw}


def extract_youtube_transcript_with_gemini(url: str) -> str | None:
    res = analyze_youtube_video(url)
    if not res:
        return None
    parts = [p for p in (res.get("summary"), res.get("visual_notes")) if p]
    return "\n\n".join(parts) if parts else None


def extract_image_visual(image_bytes: bytes, mime_type: str, context_label: str) -> str | None:
    """
    Extract text, Markdown tables, and diagram descriptions from any image bytes
    (used for PDF pages, DOCX embedded images, and PPTX slide images).
    """
    try:
        from google.genai import types
    except Exception:
        return None

    prompt = (
        f"You are extracting content from {context_label}. "
        "Always output the exact chart/diagram title, subtitle, and axis labels first before any Markdown table or bullets. "
        "Preserve all visible text accurately. "
        "Convert any charts, graphs, or tables into structured Markdown tables with exact values and labels. "
        "Describe any flowcharts or technical/science diagrams step-by-step clearly."
    )
    contents = [
        types.Part.from_bytes(data=image_bytes, mime_type=mime_type or "image/png"),
        prompt,
    ]
    return _generate_with_fallback(contents)


def extract_pdf_page_visual(png_bytes: bytes, page_number: int) -> str | None:
    return extract_image_visual(png_bytes, "image/png", f"PDF page {page_number}")


def extract_youtube_transcript_with_gemini(url: str) -> dict[str, str]:
    """
    Fallback: Use Gemini to extract spoken content and metadata from a public YouTube URL
    when youtube-transcript-api fails. Raises ValueError on missing key, rate limit,
    API error, or empty response.
    """
    client = _get_gemini_client()
    if client is None:
        raise ValueError("Gemini fallback unavailable: GEMINI_API_KEY is not configured.")

    try:
        from google.genai import types
    except Exception as exc:
        raise ValueError(f"Gemini SDK unavailable: {type(exc).__name__}") from exc

    prompt = (
        "Extract the spoken content from this public YouTube video and return ONLY valid JSON with keys:\n"
        '1. "title": The video title if visible or inferable, otherwise "".\n'
        '2. "summary": A concise 2-3 sentence summary of the video.\n'
        '3. "transcript": A clean, structured transcript of the spoken content.'
    )
    contents = [
        types.Part.from_uri(file_uri=url, mime_type="video/*"),
        prompt,
    ]

    last_err = None
    for model_name in (PRIMARY_GEMINI_MODEL, FALLBACK_GEMINI_MODEL):
        try:
            response = client.models.generate_content(model=model_name, contents=contents)
            raw = (getattr(response, "text", None) or "").strip()
            if not raw:
                raise ValueError("Gemini returned an empty response for this video.")

            try:
                start, end = raw.find("{"), raw.rfind("}") + 1
                if start != -1 and end > start:
                    parsed = json.loads(raw[start:end])
                    title = str(parsed.get("title", "")).strip()
                    summary = str(parsed.get("summary", "")).strip()
                    transcript = str(parsed.get("transcript", "")).strip()
                    if transcript:
                        return {"title": title, "summary": summary, "transcript": transcript}
            except json.JSONDecodeError:
                pass

            return {"title": "", "summary": "", "transcript": raw}
        except ValueError:
            raise
        except Exception as exc:
            last_err = exc
            msg = str(exc).lower()
            if "429" in msg or "rate" in msg or "quota" in msg or "resource_exhausted" in msg:
                continue
            raise ValueError(f"Gemini YouTube fallback failed: {exc}") from exc

    raise ValueError(f"Gemini rate limit exceeded during YouTube fallback: {last_err}")
