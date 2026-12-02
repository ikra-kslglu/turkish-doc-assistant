"""Load PDF, Markdown and plain-text files into located text sections.

Every section keeps a human-readable ``location`` (a page number for PDFs, the
nearest heading for Markdown), so answers can cite exactly where they came from.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from .text import normalize_whitespace

SUPPORTED_SUFFIXES = {".pdf", ".md", ".markdown", ".txt"}


@dataclass
class Section:
    source: str  # file name
    location: str  # "s. 3" or a heading
    text: str


def load_pdf(path: Path) -> list[Section]:
    from pypdf import PdfReader

    reader = PdfReader(str(path))
    pages = [normalize_whitespace(page.extract_text() or "") for page in reader.pages]
    if not any(pages):
        raise ValueError(
            f"{path.name}: no extractable text. It may be a scanned PDF; run OCR first."
        )
    articles = split_legal_articles(path.name, pages)
    if articles:
        return articles
    return [Section(path.name, f"s. {i}", text) for i, text in enumerate(pages, start=1) if text]


# --------------------------------------------------------------- legislation
# Turkish laws mark articles as "MADDE 1- (1) ...", "MADDE 1. - ...", "Madde 53 – ...",
# "EK MADDE 2-", "GEÇİCİ MADDE 1-". The article title sits on the line above.
_ARTICLE_RE = re.compile(
    # the dash is sometimes missing before a repeal note: "Madde 87 (Mülga: ...)"
    r"^[ \t]*((?:EK|Ek|GEÇİCİ|Geçici)[ \t]+)?(?:MADDE|Madde)[ \t]+(\d+(?:/[A-Za-z])?)"
    r"(?:[ \t]*\.?[ \t]*[-–—]|[ \t]+(?=\())",
    re.MULTILINE,
)
_PAGE_NUMBER_LINE_RE = re.compile(r"^[ \t]*[-–]?[ \t]*\d{1,4}[ \t]*[-–]?[ \t]*$", re.MULTILINE)
_FOOTNOTE_MARK_RE = re.compile(r"(?<=[a-zçğıöşüâîû)])\d{1,3}$")  # footnote numbers glued to titles
MIN_ARTICLES = 5


def split_legal_articles(source: str, pages: list[str]) -> list[Section]:
    """Split legislation into one section per article, located as
    "Madde 53 — <title> (s. 21)". Returns [] if the text does not look like a law."""
    starts: list[int] = []  # character offset where each page starts
    parts: list[str] = []
    offset = 0
    for text in pages:
        text = _PAGE_NUMBER_LINE_RE.sub("", text)
        starts.append(offset)
        parts.append(text)
        offset += len(text) + 1
    full = "\n".join(parts)

    matches = list(_ARTICLE_RE.finditer(full))
    if len(matches) < MIN_ARTICLES:
        return []

    def page_of(pos: int) -> int:
        return max(i for i, s in enumerate(starts) if s <= pos) + 1

    def title_before(pos: int) -> tuple[str, int]:
        """The short line just above an article is its title (e.g. 'Amaç ve kapsam')."""
        line_end = full.rfind("\n", 0, pos)
        for _ in range(3):  # skip up to two blank lines
            if line_end <= 0:
                return "", pos
            line_start = full.rfind("\n", 0, line_end) + 1
            line = full[line_start:line_end].strip()
            if line:
                break
            line_end = line_start - 1
        else:
            return "", pos
        line = _FOOTNOTE_MARK_RE.sub("", line)  # "Kabahatler1" -> "Kabahatler"
        if 0 < len(line) <= 90 and not line.endswith((".", ",", ";", ":")) and not _ARTICLE_RE.match(line):
            return line, line_start
        return "", pos

    blocks = []  # (start, label, title, page)
    for m in matches:
        title, start = title_before(m.start())
        raw_prefix = (m.group(1) or "").strip()
        prefix = "" if not raw_prefix else ("Ek" if raw_prefix in {"EK", "Ek"} else "Geçici")
        label = f"{prefix + ' ' if prefix else ''}Madde {m.group(2)}"
        blocks.append((start, label, title, page_of(m.start())))

    sections = []
    preamble = full[: blocks[0][0]].strip()
    if preamble:
        sections.append(Section(source, "giriş (s. 1)", preamble))
    for (start, label, title, page), nxt in zip(blocks, blocks[1:] + [None], strict=True):
        body = full[start : nxt[0] if nxt else len(full)].strip()
        location = f"{label} — {title} (s. {page})" if title else f"{label} (s. {page})"
        sections.append(Section(source, location, body))
    return sections


_HEADING_RE = re.compile(r"^(#{1,3})\s+(.+?)\s*#*\s*$", re.MULTILINE)


def load_markdown(path: Path) -> list[Section]:
    raw = path.read_text(encoding="utf-8")
    matches = list(_HEADING_RE.finditer(raw))
    if not matches:
        return [Section(path.name, "tamamı", normalize_whitespace(raw))]

    sections = []
    preamble = raw[: matches[0].start()].strip()
    if preamble:
        sections.append(Section(path.name, "giriş", normalize_whitespace(preamble)))
    for m, nxt in zip(matches, matches[1:] + [None], strict=True):
        heading = m.group(2).strip()
        body = raw[m.end() : nxt.start() if nxt else len(raw)]
        body = normalize_whitespace(body)
        if body:
            # Keep the heading in the text: it is often the best retrieval signal.
            sections.append(Section(path.name, heading, f"{heading}\n{body}"))
    return sections


def load_text(path: Path) -> list[Section]:
    return [Section(path.name, "tamamı", normalize_whitespace(path.read_text(encoding="utf-8")))]


def load_document(path: str | Path) -> list[Section]:
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        return load_pdf(path)
    if suffix in {".md", ".markdown"}:
        return load_markdown(path)
    if suffix == ".txt":
        return load_text(path)
    raise ValueError(f"Unsupported file type: {path.name} (supported: {sorted(SUPPORTED_SUFFIXES)})")


def collect_files(paths: list[str | Path]) -> list[Path]:
    """Expand directories into the supported files they contain."""
    files: list[Path] = []
    for p in map(Path, paths):
        if p.is_dir():
            files.extend(
                sorted(f for f in p.rglob("*") if f.suffix.lower() in SUPPORTED_SUFFIXES)
            )
        elif p.exists():
            files.append(p)
        else:
            raise FileNotFoundError(p)
    if not files:
        raise ValueError("No supported documents found.")
    return files
