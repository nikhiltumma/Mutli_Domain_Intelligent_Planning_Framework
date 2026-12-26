from dataclasses import dataclass
from pathlib import Path

from pypdf import PdfReader
from pypdf.errors import PdfReadError

from ..document_storage import (
    DOCUMENT_STORAGE_DIR,
    MAX_FILE_SIZE,
)


MAX_DOCUMENT_PAGES = 20
MAX_DOCUMENT_CHARACTERS = 20000


class DocumentReadError(ValueError):
    """Raised when a document cannot be processed."""


@dataclass(frozen=True)
class DocumentPage:
    page_number: int
    text: str


def validate_document_path(
    storage_path: str,
) -> Path:

    root = DOCUMENT_STORAGE_DIR.resolve()

    path = Path(storage_path).resolve()

    if not path.is_relative_to(root):
        raise DocumentReadError(
            "Document is outside the allowed storage directory."
        )

    if not path.is_file():
        raise DocumentReadError(
            "Document does not exist."
        )

    if path.suffix.lower() not in {".txt", ".pdf"}:
        raise DocumentReadError(
            "Only TXT and PDF documents are supported."
        )

    size = path.stat().st_size

    if size == 0:
        raise DocumentReadError(
            "Document is empty."
        )

    if size > MAX_FILE_SIZE:
        raise DocumentReadError(
            "Document exceeds the maximum file size."
        )

    return path


def read_txt(path: Path) -> list[DocumentPage]:

    try:
        text = path.read_text(
            encoding="utf-8-sig"
        ).strip()

    except UnicodeDecodeError as exc:
        raise DocumentReadError(
            "TXT document must use UTF-8 encoding."
        ) from exc

    if not text:
        raise DocumentReadError(
            "Document contains no readable text."
        )

    if len(text) > MAX_DOCUMENT_CHARACTERS:
        raise DocumentReadError(
            "Document exceeds the character limit."
        )

    return [
        DocumentPage(
            page_number=1,
            text=text,
        )
    ]


def read_pdf(path: Path) -> list[DocumentPage]:

    pages = []
    total_characters = 0

    try:
        with path.open("rb") as file:

            reader = PdfReader(file)

            if reader.is_encrypted:
                raise DocumentReadError(
                    "Encrypted PDFs are unsupported."
                )

            if len(reader.pages) > MAX_DOCUMENT_PAGES:
                raise DocumentReadError(
                    "PDF exceeds the page limit."
                )

            for number, page in enumerate(
                reader.pages,
                start=1,
            ):

                text = (page.extract_text() or "").strip()

                if not text:
                    raise DocumentReadError(
                        f"Page {number} contains no readable text."
                    )

                total_characters += len(text)

                if total_characters > MAX_DOCUMENT_CHARACTERS:
                    raise DocumentReadError(
                        "PDF exceeds the character limit."
                    )

                pages.append(
                    DocumentPage(
                        page_number=number,
                        text=text,
                    )
                )

    except DocumentReadError:
        raise

    except (PdfReadError, ValueError, EOFError) as exc:
        raise DocumentReadError(
            "Unable to parse the PDF document."
        ) from exc

    if not pages:
        raise DocumentReadError(
            "PDF contains no readable pages."
        )

    return pages


def read_document(
    storage_path: str,
) -> list[DocumentPage]:

    try:
        path = validate_document_path(storage_path)

        if path.suffix.lower() == ".txt":
            return read_txt(path)

        return read_pdf(path)

    except OSError as exc:
        raise DocumentReadError(
            "Unable to access the document."
        ) from exc