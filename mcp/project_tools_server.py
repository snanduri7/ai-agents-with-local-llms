"""
===============================================================================
MCP SERVER — PROJECT TOOLS
===============================================================================

WHAT ARE WE LEARNING?
---------------------
This file teaches MCP server architecture.

This server exposes tools to AI agents using the
Model Context Protocol (MCP).

The server provides:
- repository inspection
- safe file reading
- repository summaries

CORE CONCEPT:
-------------
The MCP server is NOT an AI model.

It is a TOOL PROVIDER.

Agents connect to MCP servers to:
- discover tools
- invoke tools
- retrieve structured data

This standardizes tool integration.

IMPORTANT SAFETY RULE:
----------------------
This server is READ-ONLY.

It:
- cannot modify files
- cannot run shell commands
- cannot delete data
- cannot execute arbitrary code

WHY THIS MATTERS:
-----------------
Modern AI systems separate:
    reasoning
from:
    capabilities

MCP enables:
- modular tools
- reusable integrations
- standardized orchestration

NEXT STEP:
----------
Later we will add:
- git tools
- controlled shell execution
- Kubernetes inspection
- tool orchestration
- safe automation

===============================================================================
"""

from pathlib import Path
import os
import signal
import sys
import logging
import time 

from fastmcp import FastMCP

TRACE_ENABLED = os.getenv("AGENT_TRACE", "false").lower() == "true"

logging.basicConfig(

    level=logging.INFO if TRACE_ENABLED else logging.WARNING,

    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",

)

logger = logging.getLogger(__name__)

def trace(step: str, message: str) -> None:

    if TRACE_ENABLED:

        logger.info("[%s] %s", step, message)

mcp = FastMCP("ProjectTools")

PROJECT_ROOT = Path.cwd()

MAX_FILE_SIZE = 150_000


def safe_path(relative_path: str) -> Path:
    path = (PROJECT_ROOT / relative_path).resolve()

    if not str(path).startswith(str(PROJECT_ROOT)):
        raise ValueError("Access denied.")

    return path


@mcp.tool
def list_project_files() -> list[str]:
    """
    List repository files safely.
    """
    trace("STEP-4 SERVER EXECUTES TOOL", "list_project_files() started")
    start = time.perf_counter()

    results = []

    for root, dirs, files in os.walk(PROJECT_ROOT):

        dirs[:] = [
            d for d in dirs
            if d not in {
                ".git",
                "node_modules",
                "target",
                "__pycache__",
                ".idea",
                "venv"
            }
        ]

        for file in files:
            full_path = Path(root) / file
            rel = full_path.relative_to(PROJECT_ROOT)

            results.append(str(rel))
    elapsed = time.perf_counter() - start
    trace(
        "STEP-5 SERVER RETURNS RESULT",
        f"list_project_files() returned {len(results[:300])} files in {elapsed:.2f}s"
    )
    return results[:300]


@mcp.tool
def read_project_file(relative_path: str) -> str:
    """
    Read repository file safely.
    """
    trace("STEP-4 SERVER EXECUTES TOOL", f"read_project_file({relative_path}) started")
    start = time.perf_counter()

    path = safe_path(relative_path)

    if not path.exists():
        trace("STEP-5 SERVER RETURNS RESULT", "File not found")
        return "ERROR: File not found."

    if path.stat().st_size > MAX_FILE_SIZE:
        trace("STEP-5 SERVER RETURNS RESULT", "File too large")
        return "ERROR: File too large."
    content = path.read_text(errors="replace")
    elapsed = time.perf_counter() - start
    trace(
        "STEP-5 SERVER RETURNS RESULT",
        f"read_project_file({relative_path}) returned {len(content)} chars in {elapsed:.2f}s"
    )
    return content


@mcp.tool
def summarize_repository() -> str:
    """
    Summarize repository structure.
    """

    files = list_project_files()

    return "\n".join(files[:200])

@mcp.custom_route("/health", methods=["GET"])

async def health_check(request):

    return {

        "status": "UP",

        "server": "ProjectTools"

    }

def graceful_shutdown(signum, frame):

    print("\n[ProjectTools MCP Server shutting down gracefully]")

    sys.exit(0)

if __name__ == "__main__":
    
    signal.signal(signal.SIGINT, graceful_shutdown)
    signal.signal(signal.SIGTERM, graceful_shutdown)
    mcp.run(transport="sse")
