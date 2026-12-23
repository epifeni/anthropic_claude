# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

MCP Chat: a CLI chat app (Anthropic API + MCP). A client (`main.py`) spawns an MCP server (`mcp_server.py`) over stdio, exposes its tools to Claude, and supports `@doc` mentions and `/command` prompts. Docs live in an in-memory `docs` dict in `mcp_server.py` (edits are not persisted).

## Commands

```bash
uv venv && source .venv/bin/activate
uv pip install -e .
uv run main.py [extra_server_script.py ...]   # run the chat app
uv run mcp_server.py                          # run the server standalone (stdio)
uv run mcp_client.py                          # smoke test: connects to server and prints tools
mcp dev mcp_server.py                         # MCP inspector (mcp[cli])
```

Without uv: `pip install anthropic python-dotenv prompt-toolkit "mcp[cli]"` then `python main.py`.

No tests, linting, or type checks exist in this project.

### Environment (`.env`)

- `ANTHROPIC_API_KEY` (required) and `CLAUDE_MODEL` (required; `main.py` asserts both, though the README only mentions the key).
- `USE_UV=1` makes `main.py` launch the doc server with `uv run mcp_server.py`; otherwise it uses `python mcp_server.py`. Extra server scripts passed on argv are always launched with `uv run`.

## Architecture

- `main.py` — wires everything: builds `Claude`, starts the `doc_client` MCPClient plus one client per extra server script (all in an `AsyncExitStack`), then `CliChat` + `CliApp`.
- `mcp_client.py` — `MCPClient`: thin async-context-manager wrapper around `ClientSession` over `stdio_client`. `read_resource` parses JSON when mimeType is `application/json`, else returns text.
- `mcp_server.py` — `FastMCP("DocumentMCP")` defining tools (`read_doc_contents`, `edit_document`), resources (`docs://documents`, `docs://documents/{doc_id}`), and prompts (`format`; a `summarize` prompt is still a TODO and the README's `/summarize` example depends on it).
- `core/chat.py` — `Chat.run` is the agent loop: call Claude with all tools, and while `stop_reason == "tool_use"`, execute tools and append results.
- `core/cli_chat.py` — `CliChat(Chat)` adds the CLI features: `@name` mentions are resolved via the `docs://` resources and inlined as `<document>` blocks; `/command doc_id` fetches the MCP prompt by name and uses its messages.
- `core/tools.py` — `ToolManager` aggregates tools across all clients, routes each `tool_use` to the first client that has that tool name (so tool names must be unique across servers), and wraps outputs as `tool_result` blocks.
- `core/claude.py` — Anthropic SDK wrapper; `core/cli.py` — prompt_toolkit UI (Tab completion for `/commands` and `@docs`).

## Defining MCP tools

Register tools on the server with the decorator (or `mcp.tool()(my_function)` for existing functions). Tool descriptions should:

- Begin with a one-line summary
- Provide a detailed explanation of functionality
- Explain when to use (and not use) the tool
- Include usage examples with expected input/output

Use pydantic `Field` for parameter descriptions:

```python
from pydantic import Field

def my_tool(
    param1: str = Field(description="Detailed description of this parameter"),
    param2: int = Field(description="Explain what this parameter does")
) -> ReturnType:
    """Comprehensive docstring here"""
    # Implementation
```

Note: the existing tools in `mcp_server.py` have much terser descriptions than this standard.

## Related project

`../../9 7-AnthropicApps-ClaudeCodeandComputer Use/app_starter` is a separate "Document Tools" MCP package (own `.venv`; setup via `uv venv && uv pip install -e .`, run `uv run main.py`, test `uv run pytest`; single test: `uv run pytest path::test_name`).

## Code style

- Always apply appropriate type annotations to function arguments.
