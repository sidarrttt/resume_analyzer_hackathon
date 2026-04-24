# ============================================================
# extractor.py
# ------------------------------------------------------------
# Handles reading resume files (PDF and DOCX).
#
# Python concepts demonstrated:
#   ✔ OOP — Abstract base class + concrete subclasses
#   ✔ Inheritance & Encapsulation
#   ✔ File Handling — reading binary files (PDF, DOCX)
#   ✔ Exception Handling — custom exceptions
# ============================================================

import re
import fitz                        # PyMuPDF
import docx
from abc import ABC, abstractmethod
from constants import SUPPORTED_EXTENSIONS


# ── Custom Exceptions ────────────────────────────────────────

class UnsupportedFileTypeError(Exception):
    """Raised when the uploaded file is not PDF or DOCX."""
    pass


class FileReadError(Exception):
    """Raised when a file cannot be opened or parsed."""
    pass


class EmptyResumeError(Exception):
    """Raised when no text could be extracted from the file."""
    pass


# ── Abstract Base Class ──────────────────────────────────────

class BaseExtractor(ABC):
    """
    Abstract base class for all resume extractors.
    Enforces that every extractor implements extract().

    Demonstrates:
        - Abstract classes (ABC)
        - Encapsulation via private helper _clean()
    """

    def extract(self, file_path: str) -> str:
        """
        Public method — extracts and returns cleaned text.
        Calls the subclass-specific _read() internally.
        """
        try:
            raw_text = self._read(file_path)
        except Exception as e:
            raise FileReadError(f"Could not read file '{file_path}': {e}")

        cleaned = self._clean(raw_text)

        if not cleaned.strip():
            raise EmptyResumeError(
                "No readable text found in the resume. "
                "Make sure the file is not a scanned image."
            )
        return cleaned

    @abstractmethod
    def _read(self, file_path: str) -> str:
        """Subclasses must implement this to read their file type."""
        pass

    def _clean(self, text: str) -> str:
        """
        Private helper — normalises whitespace.
        Encapsulated here so both subclasses share the same logic.
        """
        text = re.sub(r"\n{3,}", "\n\n", text)   # collapse blank lines
        text = re.sub(r"[ \t]+", " ", text)        # collapse spaces
        return text.strip()


# ── PDF Extractor ────────────────────────────────────────────

class PDFExtractor(BaseExtractor):
    """
    Extracts text from PDF files using PyMuPDF.
    Inherits from BaseExtractor.
    """

    def _read(self, file_path: str) -> str:
        doc   = fitz.open(file_path)
        pages = [page.get_text("text") for page in doc]
        doc.close()
        return "\n".join(pages)


# ── DOCX Extractor ───────────────────────────────────────────

class DOCXExtractor(BaseExtractor):
    """
    Extracts text from Word (.docx) files.
    Also reads table cells — many resumes use invisible tables for layout.
    Inherits from BaseExtractor.
    """

    def _read(self, file_path: str) -> str:
        document = docx.Document(file_path)
        lines: list[str] = []
        seen: set[str] = set()

        def add_line(text: str) -> None:
            stripped = text.strip()
            if stripped and stripped not in seen:
                seen.add(stripped)
                lines.append(stripped)

        # Normal paragraphs
        for para in document.paragraphs:
            add_line(para.text)

        # Table cells
        for table in document.tables:
            for row in table.rows:
                for cell in row.cells:
                    add_line(cell.text)

        return "\n".join(lines)


# ── Factory Function ─────────────────────────────────────────

def get_extractor(file_type: str) -> BaseExtractor:
    """
    Factory function — returns the correct extractor object
    based on the file extension string.

    Args:
        file_type: "pdf" or "docx"

    Returns:
        An instance of PDFExtractor or DOCXExtractor

    Raises:
        UnsupportedFileTypeError if file_type is not supported
    """
    file_type = file_type.lower().strip()

    if file_type not in SUPPORTED_EXTENSIONS:
        raise UnsupportedFileTypeError(
            f"'{file_type}' is not supported. "
            f"Supported types: {', '.join(SUPPORTED_EXTENSIONS)}"
        )

    extractors: dict[str, BaseExtractor] = {
        "pdf":  PDFExtractor(),
        "docx": DOCXExtractor(),
    }
    return extractors[file_type]
