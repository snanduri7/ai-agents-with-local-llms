"""
===============================================================================
LOCAL AGENT V4 — REPO WORKFLOWS
===============================================================================

WHAT ARE WE LEARNING?
---------------------
This step introduces REPOSITORY AWARENESS.

The agent can now:
- inspect repositories
- list files
- analyze project structure
- summarize architectures
- inspect configs and logs
- answer repo-aware questions

This transitions the system from:
    tool-using chatbot
to:
    repository-aware engineering assistant

CORE CONCEPT:
-------------
Modern coding agents operate on repositories,
not isolated prompts.

Repo workflows introduce:
- project structure awareness
- multi-file understanding
- dependency analysis
- architecture reasoning

IMPORTANT SAFETY RULE:
----------------------
This version remains READ-ONLY.

The agent:
- cannot modify files
- cannot run shell commands
- cannot execute code
- cannot autonomously change repositories

WHY THIS MATTERS:
-----------------
Real software engineering requires:
- understanding relationships across files
- architecture awareness
- configuration inspection
- dependency understanding

This is the beginning of repository intelligence.

NEXT STEP:
----------
Next we will build:
- MCP integration
- structured tools
- controlled shell execution
- tool orchestration
- safe automation

===============================================================================
"""

import os
import time
from pathlib import Path

from openai import OpenAI

OLLAMA_URL = "http://localhost:11434/v1"

MODEL = "qwen3-coder:30b"

PROJECT_ROOT = Path.cwd()

MAX_FILE_SIZE = 150_000

client = OpenAI(
    base_url=OLLAMA_URL,
    api_key="ollama",
)

messages = [
    {
        "role": "system",
        "content": """
You are a repository-aware engineering assistant.

Rules:
- You are READ-ONLY.
- Never pretend to modify files.
- Never invent missing repository content.
- Give production-oriented answers.
- Be concise and accurate.
"""
    }
]


def safe_path(relative_path: str) -> Path:
    path = (PROJECT_ROOT / relative_path).resolve()

    if not str(path).startswith(str(PROJECT_ROOT)):
        raise ValueError("Access outside project denied.")

    return path


def list_files(relative_path=".") -> list[str]:
    path = safe_path(relative_path)

    results = []

    for root, dirs, files in os.walk(path):
        dirs[:] = [
            d for d in dirs
            if d not in {
                ".git",
                "node_modules",
                "target",
                "__pycache__",
                ".idea",
                ".venv",
                "venv"
            }
        ]

        for file in files:
            full_path = Path(root) / file

            rel = full_path.relative_to(PROJECT_ROOT)

            results.append(str(rel))

    return results[:300]


def read_file(relative_path: str) -> str:
    path = safe_path(relative_path)

    if not path.exists():
        return "ERROR: File not found."

    if path.stat().st_size > MAX_FILE_SIZE:
        return "ERROR: File too large."

    return path.read_text(errors="replace")


def ask_agent(prompt: str) -> str:
    messages.append({
        "role": "user",
        "content": prompt
    })

    response = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        temperature=0.1,
        max_tokens=1200,
        extra_body={
            "options": {
                "num_ctx": 4096,
                "top_k": 20
            }
        }
    )

    answer = response.choices[0].message.content

    messages.append({
        "role": "assistant",
        "content": answer
    })

    return answer


def main():
    print("\nLocal Agent V4 — Repo Workflows")
    print("Commands:")
    print("  /files")
    print("  /read <file>")
    print("  /summary")
    print("  /exit")
    print()

    while True:
        user_input = input("You> ").strip()

        if user_input in {"exit", "quit", "/exit"}:
            break

        try:

            if user_input == "/files":
                files = list_files()

                print("\nRepository Files:\n")

                for file in files:
                    print(file)

                print()
                continue

            if user_input.startswith("/read "):
                file_name = user_input[len("/read "):].strip()

                content = read_file(file_name)

                prompt = f"""
Analyze this file.

FILE:
{file_name}

CONTENT:
{content}
"""

            elif user_input == "/summary":
                files = list_files()

                prompt = f"""
Analyze this repository structure.

FILES:
{chr(10).join(files)}

Explain:
1. probable technologies
2. architecture style
3. major components
4. possible risks
5. engineering observations
"""

            else:
                prompt = user_input

            start = time.perf_counter()

            answer = ask_agent(prompt)

            elapsed = time.perf_counter() - start

            print("\nAgent>\n")
            print(answer)

            print(f"\n[Response generated in {elapsed:.2f} seconds]\n")

        except Exception as exc:
            print(f"\nERROR: {exc}\n")


if __name__ == "__main__":
    main()
