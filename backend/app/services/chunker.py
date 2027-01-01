from dataclasses import dataclass
import re


@dataclass
class Chunk:
    text: str
    index: int


_SECTION_SPLIT_RE = re.compile(r"(?=\[(?:Slide|Page)\s+\d+\])")


def _split_window(text: str, chunk_size: int, overlap: int, max_remaining: int) -> list[str]:
    out: list[str] = []
    start = 0
    n = len(text)

    while start < n and len(out) < max_remaining:
        end = min(start + chunk_size, n)
        window = text[start:end]

        if end < n:
            break_points = [
                window.rfind("\n\n"),
                window.rfind(". "),
                window.rfind("\n"),
                window.rfind(" "),
            ]
            valid_breaks = [bp for bp in break_points if bp > chunk_size * 0.55]
            cut = max(valid_breaks) if valid_breaks else -1
            if cut != -1:
                end = start + cut + 1
                window = text[start:end]

        cleaned = window.strip()
        if cleaned:
            out.append(cleaned)

        if end >= n:
            break
        start = max(0, end - overlap)

    return out


def chunk_text(
    text: str,
    chunk_size: int = 900,
    overlap: int = 120,
    max_chunks: int = 50,
) -> list[Chunk]:
    text = text.strip()
    if not text:
        return []

    sections = [s.strip() for s in _SECTION_SPLIT_RE.split(text) if s.strip()]
    raw_chunks: list[str] = []

    if len(sections) > 1 or (sections and _SECTION_SPLIT_RE.match(sections[0])):
        for sec in sections:
            if len(raw_chunks) >= max_chunks:
                break
            if len(sec) <= 1500:
                raw_chunks.append(sec)
            else:
                raw_chunks.extend(_split_window(sec, chunk_size, overlap, max_chunks - len(raw_chunks)))
    else:
        raw_chunks = _split_window(text, chunk_size, overlap, max_chunks)

    return [Chunk(text=c, index=i) for i, c in enumerate(raw_chunks[:max_chunks])]
