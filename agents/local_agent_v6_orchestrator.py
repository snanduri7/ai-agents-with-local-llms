"""
===============================================================================
LOCAL AGENT V6 — TOOL ORCHESTRATION
===============================================================================

WHAT ARE WE LEARNING?
---------------------
This step introduces TOOL ORCHESTRATION.

The agent can now:
- plan workflows
- invoke multiple MCP tools
- combine evidence
- reason across multiple files
- generate repo-level analysis

This is the transition from:
    tool-using assistant
to:
    orchestrating agent

CORE CONCEPT:
-------------
Modern AI systems do NOT use one tool call.

They:
- plan
- invoke tools
- collect evidence
- reason iteratively
- synthesize results

This file demonstrates the first orchestrated workflow.

WORKFLOW:
---------
User Request
    ↓
Planner Logic
    ↓
MCP Tool Calls
    ↓
Evidence Aggregation
    ↓
LLM Reasoning
    ↓
Final Engineering Analysis

IMPORTANT SAFETY RULE:
----------------------
This version remains READ-ONLY.

The agent:
- cannot modify files
- cannot execute shell commands
- cannot commit code
- cannot autonomously change repositories

WHY THIS MATTERS:
-----------------
This is the architectural foundation for:
- coding agents
- debugging agents
- repo assistants
- autonomous planners
- enterprise AI workflows

NEXT STEP:
----------
Future versions may introduce:
- git tools
- shell tools
- Kubernetes inspection
- Docker inspection
- planner agents
- autonomous debugging

===============================================================================
"""

import asyncio
import logging
import os
import time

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

logger = logging.getLogger("local-agent-v6")


def trace(step: str, message: str):
    if TRACE_ENABLED:
        logger.info("[%s] %s", step, message)


ollama_client = OpenAI(
    base_url=OLLAMA_URL,
    api_key="ollama",
)


def extract_tool_text(result) -> str:
    if hasattr(result, "data") and result.data:
        return str(result.data)

    if hasattr(result, "content") and result.content:
        first = result.content[0]

        if hasattr(first, "text"):
            return first.text

        return str(first)

    return str(result)


def ask_llm(prompt: str) -> str:

    trace(
        "STEP-6 LLM REASONING",
        f"Sending aggregated evidence to model: {MODEL}"
    )

    response = ollama_client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": """
You are a senior repository analysis agent.

Rules:
- Use only provided evidence.
- Never invent repository content.
- Give production-grade engineering analysis.
- Focus on architecture, risks, technologies,
  structure, and operational observations.
"""
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.1,
        max_tokens=1500,
        extra_body={
            "options": {
                "num_ctx": 4096,
                "top_k": 20
            }
        }
    )

    return response.choices[0].message.content


async def analyze_repository():

    async with Client(MCP_URL) as mcp_client:

        start = time.perf_counter()

        # =====================================================
        # STEP 1 — GET REPO SUMMARY
        # =====================================================

        trace(
            "STEP-1 MCP TOOL CALL",
            "Calling summarize_repository()"
        )

        summary_result = await mcp_client.call_tool(
            "summarize_repository",
            {}
        )

        repo_summary = extract_tool_text(summary_result)

        trace(
            "STEP-2 MCP RESULT",
            f"Received repository summary ({len(repo_summary)} chars)"
        )

        # =====================================================
        # STEP 2 — ASK LLM WHAT FILES TO INSPECT
        # =====================================================

        trace(
            "STEP-3 PLANNING",
            "LLM selecting important files to inspect"
        )

        planning_prompt = f"""
Repository structure:

{repo_summary}

Based on this repository structure,
identify the 5 most important files to inspect.

Return only file paths.
One per line.
"""

        important_files_response = ask_llm(planning_prompt)

        important_files = []

        for line in important_files_response.splitlines():

            line = line.strip()

            if not line:
                continue

            if "/" in line or "." in line:
                important_files.append(line)

        important_files = important_files[:5]

        trace(
            "STEP-4 PLAN CREATED",
            f"Selected files: {important_files}"
        )

        # =====================================================
        # STEP 3 — READ IMPORTANT FILES
        # =====================================================

        collected_evidence = []

        for file_path in important_files:

            trace(
                "STEP-5 MCP TOOL CALL",
                f"Reading file: {file_path}"
            )

            try:

                file_result = await mcp_client.call_tool(
                    "read_project_file",
                    {
                        "relative_path": file_path
                    }
                )

                file_content = extract_tool_text(file_result)

                collected_evidence.append(
                    f"""
FILE: {file_path}

CONTENT:
{file_content}
"""
                )

                trace(
                    "STEP-6 MCP RESULT",
                    f"Read file successfully: {file_path}"
                )

            except Exception as exc:

                trace(
                    "STEP-6 MCP RESULT",
                    f"Failed reading file {file_path}: {exc}"
                )

        # =====================================================
        # STEP 4 — FINAL ENGINEERING ANALYSIS
        # =====================================================

        final_prompt = f"""
You are analyzing a software repository.

REPOSITORY SUMMARY:
{repo_summary}

IMPORTANT FILES ANALYZED:
{chr(10).join(collected_evidence)}

Generate:
1. probable architecture
2. technology stack
3. engineering observations
4. production risks
5. operational concerns
6. probable scalability concerns
7. recommended next inspection areas
"""

        final_answer = ask_llm(final_prompt)

        elapsed = time.perf_counter() - start

        print("\n====================================================")
        print("FINAL ENGINEERING ANALYSIS")
        print("====================================================\n")

        print(final_answer)

        print(
            f"\n[End-to-end orchestration completed in {elapsed:.2f} seconds]\n"
        )


async def main():

    print("\nLOCAL AGENT V6 — TOOL ORCHESTRATION")
    print()
    print("Commands:")
    print("  /analyze-repo")
    print("  /exit")
    print()

    while True:

        user_input = input("You> ").strip()

        if user_input in {"exit", "quit", "/exit"}:
            break

        if user_input == "/analyze-repo":

            try:
                await analyze_repository()

            except Exception as exc:
                print(f"\nERROR: {exc}\n")

            continue

        print("Unknown command.")


if __name__ == "__main__":
    asyncio.run(main())
