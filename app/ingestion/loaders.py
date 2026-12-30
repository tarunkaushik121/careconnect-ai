
import csv
from collections.abc import Callable
from pathlib import Path

from bs4 import BeautifulSoup
from docx import Document as WordDocument
from docx.table import Table
from langchain_core.documents import Document
from pypdf import PdfReader


# -----------------------------------------
# Shared helpers
# -----------------------------------------

def base_metadata(path: Path) -> dict:
    return {
        "source": path.name,
        "file_type": path.suffix.lower().lstrip("."),
    }


def markdown_table(rows: list[list[str]]) -> str:
    if not rows:
        return ""

    cleaned = [
        [str(cell).strip().replace("|", "/") for cell in row]
        for row in rows
    ]

    headers = cleaned[0]
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]

    for row in cleaned[1:]:
        lines.append("| " + " | ".join(row) + " |")

    return "\n".join(lines)


# -----------------------------------------
# Markdown and TXT
# -----------------------------------------

def load_text(path: Path) -> list[Document]:
    content = path.read_text(encoding="utf-8")

    return [
        Document(
            page_content=content,
            metadata=base_metadata(path),
        )
    ]


# -----------------------------------------
# PDF Loader
# -----------------------------------------

def load_pdf(path: Path) -> list[Document]:
    reader = PdfReader(path)
    documents = []

    for page_number, page in enumerate(reader.pages):
        content = page.extract_text() or ""

        if not content.strip():
            continue

        documents.append(
            Document(
                page_content=content,
                metadata={
                    **base_metadata(path),
                    "page": page_number,
                },
            )
        )

    return documents


# -----------------------------------------
# DOCX Loader
# -----------------------------------------

def load_docx(path: Path) -> list[Document]:
    word_doc = WordDocument(path)
    parts = []

    for block in word_doc.iter_inner_content():

        if isinstance(block, Table):
            rows = [
                [cell.text for cell in row.cells]
                for row in block.rows
            ]

            parts.append(markdown_table(rows))
            continue

        text = block.text.strip()

        if not text:
            continue

        style = block.style.name if block.style else ""

        if style == "Title":
            parts.append(f"# {text}")

        elif style.startswith("Heading "):
            level = style.removeprefix("Heading ")

            if level.isdigit():
                parts.append(
                    f"{'#' * min(int(level), 6)} {text}"
                )
            else:
                parts.append(text)

        else:
            parts.append(text)

    return [
        Document(
            page_content="\n\n".join(parts),
            metadata={
                **base_metadata(path),
                "title": word_doc.core_properties.title
                or path.stem,
            },
        )
    ]


# -----------------------------------------
# HTML Loader
# -----------------------------------------

def load_html(path: Path) -> list[Document]:
    content = path.read_text(encoding="utf-8")
    soup = BeautifulSoup(content, "html.parser")

    title = (
        soup.title.get_text(strip=True)
        if soup.title
        else path.stem
    )

    for tag in soup([
        "script",
        "style",
        "nav",
        "footer",
        "header",
        "aside",
        "noscript",
    ]):
        tag.decompose()

    parts = []

    for element in (soup.body or soup).find_all([
        "h1", "h2", "h3", "h4",
        "p", "li", "table",
    ]):

        if element.find_parent(["table", "li"]):
            continue

        if element.name == "table":
            rows = [
                [
                    cell.get_text(" ", strip=True)
                    for cell in row.find_all(["th", "td"])
                ]
                for row in element.find_all("tr")
            ]

            parts.append(markdown_table(rows))

        elif element.name.startswith("h"):
            level = int(element.name[1])
            parts.append(
                f"{'#' * level} "
                f"{element.get_text(' ', strip=True)}"
            )

        else:
            text = element.get_text(" ", strip=True)

            if text:
                parts.append(
                    f"- {text}"
                    if element.name == "li"
                    else text
                )

    return [
        Document(
            page_content="\n\n".join(parts),
            metadata={
                **base_metadata(path),
                "title": title,
            },
        )
    ]


# -----------------------------------------
# CSV Loader
# -----------------------------------------

def load_csv(path: Path) -> list[Document]:
    documents = []

    with path.open(
        "r",
        encoding="utf-8-sig",
        newline="",
    ) as file:

        reader = csv.DictReader(file)

        for row_number, row in enumerate(
            reader,
            start=1,
        ):
            content = "\n".join(
                f"{key}: {value}"
                for key, value in row.items()
                if key and value
            )

            if not content.strip():
                continue

            documents.append(
                Document(
                    page_content=content,
                    metadata={
                        **base_metadata(path),
                        "row": row_number,
                    },
                )
            )

    return documents


# -----------------------------------------
# Loader Registry
# -----------------------------------------

LOADERS: dict[
    str,
    Callable[[Path], list[Document]],
] = {
    ".md": load_text,
    ".txt": load_text,
    ".pdf": load_pdf,
    ".docx": load_docx,
    ".html": load_html,
    ".htm": load_html,
    ".csv": load_csv,
}

SUPPORTED = set(LOADERS)


def load_file(path: Path) -> list[Document]:
    loader = LOADERS.get(path.suffix.lower())

    if loader is None:
        raise ValueError(
            f"Unsupported document type: {path.suffix}"
        )

    return loader(path)


def load_path(path: str | Path) -> list[Document]:
    path = Path(path)

    if path.is_file():
        return load_file(path)

    if not path.is_dir():
        raise FileNotFoundError(path)

    documents = []

    for file_path in sorted(path.rglob("*")):
        if (
            file_path.is_file()
            and file_path.suffix.lower() in SUPPORTED
        ):
            documents.extend(load_file(file_path))

    return documents


# Backward compatibility for Module 01
def load_documents() -> list[Document]:
    from app.config import ROOT

    documents = load_path(ROOT / "data" / "sample")

    if not documents:
        raise ValueError("No healthcare documents found")

    return documents


from pathlib import Path


def load_path(path: str | Path) -> list:
    """Load supported documents from a file or directory."""

    path = Path(path)

    if path.is_file():
        return load_file(path)

    if not path.is_dir():
        raise FileNotFoundError(
            f"File or directory not found: {path}"
        )

    documents = []

    for file_path in sorted(path.rglob("*")):
        if not file_path.is_file():
            continue

        if file_path.suffix.lower() not in LOADERS:
            continue

        documents.extend(load_file(file_path))

    return documents

