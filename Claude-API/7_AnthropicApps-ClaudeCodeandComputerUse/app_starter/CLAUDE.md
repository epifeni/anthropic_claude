# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

Document Tools: a Python package of document-conversion tools exposed through an MCP server (`FastMCP("docs")`) for AI assistants.

## Commands

```bash
uv venv && source .venv/bin/activate
uv pip install -e .
uv run main.py                        # start the MCP server (stdio)
uv run pytest                         # all tests
uv run pytest tests/test_document.py::TestDocumentPathToMarkdown::test_missing_file_raises   # single test
mcp dev main.py                       # MCP inspector (from mcp[cli])
```

The first `uv run` after a dependency change re-syncs the environment, and the PDF/DOCX tests are slow (~1 minute total), so allow for long timeouts.

No linting or type-check tooling is configured.

## Architecture

- `main.py` creates the `FastMCP` server and registers each tool with `mcp.tool()(fn)`. A tool is only exposed once it is imported and registered here.
- `tools/` holds plain Python functions, one module per area (`document.py`, `math.py`). They are ordinary functions, so they can be unit-tested without the server.
- `tools/document.py`: `binary_document_to_markdown(bytes, file_type)` is the core conversion (via `markitdown`, using `BytesIO` + `StreamInfo(extension=...)`). `document_path_to_markdown(file_path)` reads a PDF/DOCX from disk, validates the extension (case-insensitive; `FileNotFoundError` / `ValueError` otherwise) and delegates to the binary function. Reuse the binary function for any new format support.
- `tests/fixtures/` has `mcp_docs.pdf` and `mcp_docs.docx` used by the tests.

## Defining MCP tools

Tools are defined as Python functions and registered with the MCP server:

```python
mcp.tool()(my_function)
```

Tool descriptions (the docstring) should:

- Begin with a one-line summary
- Provide a detailed explanation of functionality
- Explain when to use (and not use) the tool
- Include usage examples with expected input/output

Use `Field` from pydantic for parameter descriptions (see `tools/math.py` for the reference style):

```python
from pydantic import Field

def my_tool(
    param1: str = Field(description="Detailed description of this parameter"),
    param2: int = Field(description="Explain what this parameter does")
) -> ReturnType:
    """Comprehensive docstring here"""
    # Implementation
```

Raise exceptions for failures (FastMCP turns them into error results) instead of returning error text as normal output.

## Code style

- Always apply appropriate type annotations to function arguments.
