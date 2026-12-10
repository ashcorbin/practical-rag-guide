"""Document loading demo for the Practical RAG Guide (Part 2).

Walks a folder and turns PDF, HTML, Markdown and plain-text files into one
common record: clean text plus metadata (source, type, title, page).

    pip install -r examples/requirements.txt
    python examples/02-pipeline/load_documents.py            # bundled samples
    python examples/02-pipeline/load_documents.py path/to/folder
"""

from __future__ import annotations

import re
import sys
import unicodedata
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

from bs4 import BeautifulSoup
from pypdf import PdfReader


@dataclass
class Document:
    text: str
    metadata: dict = field(default_factory=dict)


# ---------- cleaning ----------

def clean_text(text: str) -> str:
    """Normalize the small mess that every format leaves behind."""
    text = unicodedata.normalize("NFKC", text)        # ligatures, full-width chars
    text = text.replace("­", "")                  # soft hyphens
    text = re.sub(r"(\w)-\n(\w)", r"\1\2", text)       # words hyphenated across lines
    text = re.sub(r"[ \t]+", " ", text)                # runs of spaces and tabs
    text = re.sub(r" *\n *", "\n", text)               # spaces around newlines
    text = re.sub(r"\n{3,}", "\n\n", text)             # keep paragraphs, drop gaps
    return text.strip()


def read_text_file(path: Path) -> str:
    """Read text whose encoding we don't know: try UTF-8 first, then Windows-1252."""
    raw = path.read_bytes()
    try:
        return raw.decode("utf-8-sig")  # also strips a byte-order mark if present
    except UnicodeDecodeError:
        return raw.decode("cp1252", errors="replace")


# ---------- one loader per format ----------

def load_pdf(path: Path) -> list[Document]:
    reader = PdfReader(path)
    if reader.is_encrypted:
        reader.decrypt("")  # many "protected" PDFs open with an empty password
    pages = [page.extract_text() or "" for page in reader.pages]
    pages = remove_repeated_lines(pages)
    title = (reader.metadata.title if reader.metadata else None) or path.stem

    docs = []
    for number, text in enumerate(pages, start=1):
        text = clean_text(text)
        if not text:
            print(f"  ! {path.name} page {number}: no text layer (scanned? needs OCR)")
            continue
        docs.append(Document(text, {"source": str(path), "type": "pdf",
                                    "title": title, "page": number}))
    return docs


def remove_repeated_lines(pages: list[str], threshold: float = 0.6, edge: int = 2) -> list[str]:
    """Drop running headers and footers: lines near the top or bottom of a page
    that repeat on most pages, plus bare page numbers there."""
    page_number = re.compile(r"^(page )?\d+( of \d+)?$", re.IGNORECASE)

    def edges(lines):  # only the first and last few lines can be headers or footers
        return set(lines[:edge] + lines[-edge:])

    split = [[line.strip() for line in page.splitlines()] for page in pages]
    counts = Counter(line for lines in split for line in edges(lines))
    repeated = {line for line, n in counts.items()
                if line and len(pages) >= 3 and n / len(pages) >= threshold}
    cleaned = []
    for lines in split:
        drop = {line for line in edges(lines) if line in repeated or page_number.match(line)}
        cleaned.append("\n".join(line for line in lines if line not in drop))
    return cleaned


def load_html(path: Path) -> list[Document]:
    soup = BeautifulSoup(read_text_file(path), "html.parser")
    title = soup.title.get_text(strip=True) if soup.title else path.stem
    for tag in soup(["script", "style", "noscript", "nav", "header", "footer", "aside", "form"]):
        tag.decompose()  # remove page chrome, keep the content
    body = soup.find("main") or soup.find("article") or soup.body or soup
    text = body.get_text(separator="\n")
    return [Document(clean_text(text), {"source": str(path), "type": "html", "title": title})]


def load_markdown(path: Path) -> list[Document]:
    text = read_text_file(path)
    meta = {"source": str(path), "type": "markdown", "title": path.stem}
    front = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    if front:  # simple "key: value" front matter
        for line in front.group(1).splitlines():
            key, sep, value = line.partition(":")
            if sep and key.strip() in {"title", "author", "date"}:
                meta[key.strip()] = value.strip().strip("\"'")
        text = text[front.end():]
    heading = re.search(r"^# (.+)$", text, re.MULTILINE)
    if heading and meta["title"] == path.stem:
        meta["title"] = heading.group(1).strip()
    return [Document(clean_text(text), meta)]


def load_text(path: Path) -> list[Document]:
    return [Document(clean_text(read_text_file(path)),
                     {"source": str(path), "type": "text", "title": path.stem})]


LOADERS = {".pdf": load_pdf, ".html": load_html, ".htm": load_html,
           ".md": load_markdown, ".markdown": load_markdown, ".txt": load_text}


def load_directory(folder: Path) -> list[Document]:
    docs: list[Document] = []
    for path in sorted(folder.rglob("*")):
        loader = LOADERS.get(path.suffix.lower())
        if not path.is_file() or loader is None:
            continue
        try:
            loaded = loader(path)
        except Exception as error:  # one bad file shouldn't stop the whole run
            print(f"  ! skipped {path.name}: {error}")
            continue
        docs.extend(d for d in loaded if d.text)
        print(f"  {path.name}: {len(loaded)} document(s)")
    return docs


def main() -> None:
    default = Path(__file__).parent / "sample-docs"
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else default
    print(f"Loading from {folder.resolve()}")
    docs = load_directory(folder)
    print(f"\nLoaded {len(docs)} documents.\n")
    for doc in docs[:5]:
        preview = doc.text[:120].replace("\n", " ")
        print(f"{doc.metadata}\n  {preview}...\n")


if __name__ == "__main__":
    main()
