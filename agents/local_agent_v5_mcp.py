"""
===============================================================================
LOCAL AGENT V5 — REAL MCP CLIENT
===============================================================================

WHAT ARE WE LEARNING?
---------------------
This file shows the real MCP client flow.

The client:
1. Connects to MCP server
2. Lists available MCP tools
3. Calls MCP tools
4. Receives tool results
5. Sends tool results to local Ollama model
6. Prints final model response

FLOW:
-----
User
  ↓
Client command
  ↓
MCP tool call
  ↓
MCP server executes tool
  ↓
MCP result returns to client
  ↓
Client sends result to LLM
  ↓
Final answer

===============================================================================
"""

import asyncio
import os
import time
import logging

from fastmcp import Client
from openai import OpenAI

OLLAMA_URL = "http://localhost:11434/v1"
MCP_URL = "http://127.0.0.1:8000/sse"
MODEL = "qwen3-coder:30b"

TRACE_ENABLED = os.getenv("AGENT_TRACE", "false").lower() == "true"

logging.basicConfig(
    level=logging.INFO if TRACE_ENABLED else logging.WARNING,
    format="%(asctime)s | %(levelname)s | %(message)s",
)

logger = logging.getLogger("local-agent-v5")


def trace(step: str, message: str) -> None:
    if TRACE_ENABLED:
        logger.info("[%s] %s", step, message)


ollama_client = OpenAI(
    base_url=OLLAMA_URL,
    api_key="ollama",
)


def extract_tool_text(result) -> str:
    """
    FastMCP tool results can appear as:
    - result.data
    - result.content[0].text
    depending on version/tool return type.
    This helper normalizes it.
    """
    if hasattr(result, "data") and result.data is not None:
        return str(result.data)

    if hasattr(result, "content") and result.content:
        first = result.content[0]
        if hasattr(first, "text"):
            return first.text
        return str(first)

    return str(result)


def ask_llm(prompt: str) -> str:
    trace("STEP-6 AGENT REASONS AGAIN", f"Sending MCP result to model: {MODEL}")

    response = ollama_client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": """
You are a repository-aware engineering assistant.

Use the MCP tool result as factual input.
Do not invent repository content.
Be concise, practical, and production-oriented.
""",
            },
            {
                "role": "user",
                "content": prompt,
            },
        ],
        temperature=0.1,
        max_tokens=1200,
        extra_body={
            "options": {
                "num_ctx": 4096,
                "top_k": 20,
            }
        },
    )

    return response.choices[0].message.content


async def list_mcp_tools() -> None:
    async with Client(MCP_URL) as mcp_client:
        trace("STEP-3 CLIENT REQUESTS TOOL", "Calling MCP list_tools()")

        tools = await mcp_client.list_tools()

        trace("STEP-5 CLIENT RECEIVES RESULT", f"Received {len(tools)} MCP tools")

        print("\nAvailable MCP Tools:\n")
        for tool in tools:
            print(f"- {tool.name}: {tool.description}")


async def summarize_repo() -> None:
    async with Client(MCP_URL) as mcp_client:
        start = time.perf_counter()

        trace("STEP-3 CLIENT REQUESTS TOOL", "Calling MCP tool: summarize_repository")

        result = await mcp_client.call_tool("summarize_repository", {})

        tool_text = extract_tool_text(result)

        trace(
            "STEP-5 CLIENT RECEIVES RESULT",
            f"Received summarize_repository result, {len(tool_text)} chars",
        )

        prompt = f"""
MCP tool returned this repository file summary:

{tool_text}

Analyze this repository and explain:
1. probable technology stack
2. probable architecture
3. important files to inspect next
4. risks or missing information
"""

        answer = ask_llm(prompt)

        elapsed = time.perf_counter() - start

        print("\nAgent>\n")
        print(answer)
        print(f"\n[End-to-end response generated in {elapsed:.2f} seconds]\n")


async def read_file(relative_path: str) -> None:
    async with Client(MCP_URL) as mcp_client:
        start = time.perf_counter()

        trace(
            "STEP-3 CLIENT REQUESTS TOOL",
            f"Calling MCP tool: read_project_file(relative_path={relative_path})",
        )

        result = await mcp_client.call_tool(
            "read_project_file",
            {"relative_path": relative_path},
        )

        tool_text = extract_tool_text(result)

        trace(
            "STEP-5 CLIENT RECEIVES RESULT",
            f"Received read_project_file result, {len(tool_text)} chars",
        )

        prompt = f"""
MCP tool read this file:

FILE:
{relative_path}

CONTENT:
{tool_text}

Analyze this file. Explain:
1. what it does
2. important production concerns
3. possible improvements
4. what related files should be inspected next
"""

        answer = ask_llm(prompt)

        elapsed = time.perf_counter() - start

        print("\nAgent>\n")
        print(answer)
        print(f"\n[End-to-end response generated in {elapsed:.2f} seconds]\n")


async def main() -> None:
    print("\nLocal Agent V5 — Real MCP Client")
    print("Commands:")
    print("  /tools")
    print("  /summary")
    print("  /read <file>")
    print("  /exit")
    print()

    while True:
        user_input = input("You> ").strip()

        if user_input in {"exit", "quit", "/exit"}:
            break

        if user_input == "/tools":
            await list_mcp_tools()
            continue

        if user_input == "/summary":
            await summarize_repo()
            continue

        if user_input.startswith("/read "):
            relative_path = user_input[len("/read "):].strip()
            await read_file(relative_path)
            continue

        print("Unknown command. Use /tools, /summary, /read <file>, or /exit.")


if __name__ == "__main__":
    asyncio.run(main())
