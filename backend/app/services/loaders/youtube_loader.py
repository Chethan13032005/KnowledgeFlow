import re
from urllib.parse import parse_qs, urlparse

from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import (
    NoTranscriptFound,
    TranscriptsDisabled,
    VideoUnavailable,
)


def extract_youtube_video_id(url_or_id: str) -> str:
    value = url_or_id.strip()

    if re.fullmatch(r"[a-zA-Z0-9_-]{11}", value):
        return value

    parsed = urlparse(value)

    if parsed.hostname in {"youtu.be", "www.youtu.be"}:
        video_id = parsed.path.strip("/").split("/")[0]
        if video_id:
            return video_id

    if parsed.hostname and "youtube.com" in parsed.hostname:
        query_video_id = parse_qs(parsed.query).get("v", [None])[0]
        if query_video_id:
            return query_video_id

        parts = [part for part in parsed.path.split("/") if part]

        if "shorts" in parts:
            index = parts.index("shorts")
            if index + 1 < len(parts):
                return parts[index + 1]

        if "embed" in parts:
            index = parts.index("embed")
            if index + 1 < len(parts):
                return parts[index + 1]

    raise ValueError("Invalid YouTube URL or video ID.")


def transcript_items_to_text(items) -> str:
    lines = []

    for item in items:
        if isinstance(item, dict):
            text = item.get("text", "")
            start = item.get("start")
        else:
            text = getattr(item, "text", "")
            start = getattr(item, "start", None)

        text = str(text).replace("\n", " ").strip()

        if not text:
            continue

        if start is not None:
            minute = int(float(start) // 60)
            second = int(float(start) % 60)
            lines.append(f"[{minute:02d}:{second:02d}] {text}")
        else:
            lines.append(text)

    return "\n".join(lines)


def fetch_transcript(video_id: str):
    api = YouTubeTranscriptApi()

    try:
        return api.fetch(video_id, languages=["en", "en-US", "hi"])
    except NoTranscriptFound:
        transcript_list = api.list(video_id)

        try:
            transcript = transcript_list.find_transcript(["en", "en-US", "hi"])
            return transcript.fetch()
        except NoTranscriptFound:
            pass

        try:
            transcript = transcript_list.find_generated_transcript(["en", "en-US", "hi"])
            return transcript.fetch()
        except NoTranscriptFound:
            pass

        for transcript in transcript_list:
            return transcript.fetch()

        raise


def load_youtube_transcript(url_or_id: str) -> dict:
    video_id = extract_youtube_video_id(url_or_id)
    source_url = f"https://www.youtube.com/watch?v={video_id}"
    text = ""
    summary = None
    title = ""
    used_gemini_fallback = False

    try:
        transcript = fetch_transcript(video_id)
        text = transcript_items_to_text(transcript)
    except AttributeError:
        try:
            transcript = YouTubeTranscriptApi.get_transcript(video_id, languages=["en", "en-US", "hi"])
            text = transcript_items_to_text(transcript)
        except Exception:
            text = ""
    except (NoTranscriptFound, TranscriptsDisabled, VideoUnavailable):
        text = ""
    except Exception:
        text = ""

    if not text.strip():
        from app.services.gemini_helper import extract_youtube_transcript_with_gemini

        fallback = extract_youtube_transcript_with_gemini(source_url)
        text = (fallback.get("transcript") or "").strip()
        summary = (fallback.get("summary") or "").strip() or None
        title = (fallback.get("title") or "").strip()
        used_gemini_fallback = True

    if not text.strip():
        raise ValueError("Transcript was fetched but empty.")

    header_lines = [f"YouTube video ID: {video_id}", f"URL: {source_url}"]
    if title:
        header_lines.insert(0, f"Title: {title}")
    combined_text = "\n".join(header_lines) + f"\n\nTranscript:\n{text}"

    if not used_gemini_fallback:
        try:
            from app.services.gemini_helper import analyze_youtube_video

            extra = analyze_youtube_video(source_url)
            if extra:
                summary = extra.get("summary") or None
                visual_notes = extra.get("visual_notes") or ""
                extra_sections = []
                if summary:
                    extra_sections.append(f"Video Summary:\n{summary}")
                if visual_notes:
                    extra_sections.append(f"Visual & Slide Notes:\n{visual_notes}")
                if extra_sections:
                    combined_text = f"{combined_text}\n\n" + "\n\n".join(extra_sections)
        except Exception:
            pass

    return {
        "video_id": video_id,
        "title": title or None,
        "source_name": f"youtube_{video_id}",
        "text": combined_text,
        "source_url": source_url,
        "summary": summary,
        "extraction_method": "gemini_fallback" if used_gemini_fallback else "youtube_transcript_api",
    }