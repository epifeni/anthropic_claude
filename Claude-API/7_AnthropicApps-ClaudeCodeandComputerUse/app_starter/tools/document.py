import os
from io import BytesIO

from markitdown import MarkItDown, StreamInfo
from pydantic import Field

SUPPORTED_EXTENSIONS = ("pdf", "docx")


def binary_document_to_markdown(binary_data: bytes, file_type: str) -> str:
    """Converts binary document data to markdown-formatted text."""
    md = MarkItDown()
    file_obj = BytesIO(binary_data)
    stream_info = StreamInfo(extension=file_type)
    result = md.convert(file_obj, stream_info=stream_info)
    return result.text_content


def document_path_to_markdown(
    file_path: str = Field(
        description="Path to a PDF or DOCX file on disk. Supports '~' expansion."
    ),
) -> str:
    """Convert a PDF or DOCX file on disk to markdown.

    Reads the file at the given path, detects its type from the file
    extension (case-insensitive), and returns the contents as
    markdown-formatted text.

    When to use:
    - When you have a file path to a PDF or DOCX and need its text content
    - When you need document structure (headings, lists, tables) preserved

    When not to use:
    - For file types other than PDF or DOCX (raises ValueError)
    - When you already have the raw bytes (use binary_document_to_markdown)

    Raises:
    - FileNotFoundError: the path does not exist or is not a file
    - ValueError: the file extension is not 'pdf' or 'docx'

    Examples:
    >>> document_path_to_markdown("~/reports/q3.pdf")
    '# Q3 Report\n\nRevenue grew...'
    >>> document_path_to_markdown("/data/spec.docx")
    '# Specification\n\n- Requirement one...'
    """
    path = os.path.expanduser(file_path)
    if not os.path.isfile(path):
        raise FileNotFoundError(f"File not found: {file_path}")

    extension = os.path.splitext(path)[1].lstrip(".").lower()
    if extension not in SUPPORTED_EXTENSIONS:
        raise ValueError(
            f"Unsupported file type '.{extension}'. "
            f"Supported types: {', '.join(SUPPORTED_EXTENSIONS)}"
        )

    with open(path, "rb") as f:
        binary_data = f.read()

    return binary_document_to_markdown(binary_data, extension)
