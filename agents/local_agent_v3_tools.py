"""
===============================================================================
LOCAL AGENT V3 — SAFE TOOLS
===============================================================================

WHAT ARE WE LEARNING?
---------------------
This step introduces TOOLS.

The agent can now:
- inspect local files
- read source code
- analyze logs
- summarize repositories

This is the first transition from:
    chatbot
to:
    tool-using agent

CORE CONCEPT:
-------------
LLMs become much more powerful when connected to tools.

This file teaches:
- safe filesystem access
- controlled tool execution
- tool routing
- repo inspection basics

IMPORTANT SAFETY RULE:
----------------------
This version is READ-ONLY.

The agent:
- CANNOT modify files
- CANNOT run shell commands
- CANNOT delete anything
- CANNOT execute arbitrary code

WHY THIS MATTERS:
-----------------
Modern AI systems are:
    LLM + tools + orchestration

This is the first real tool integration.

NEXT STEP:
----------
Later we will add:
- MCP integration
- controlled shell execution
- repo workflows
- multi-tool orchestration

===============================================================================
"""

import time
from pathlib import Path

from openai import OpenAI

OLLAMA_URL = "http://localhost:11434/v1"

MODEL = "qwen3-coder:30b"

PROJECT_ROOT = Path.cwd()

MAX_FILE_SIZE = 200_000

client = OpenAI(
    base_url=OLLAMA_URL,
    api_key="ollama",
)

messages = [
    {
        "role": "system",
        "content": """
You are a safe local engineering assistant.

Rules:
- You may analyze files provided by tools.
- You are READ-ONLY.
- Never pretend to modify files.
- Never invent missing file content.
- Be concise and production-oriented.
"""
    }
]


def safe_read_file(relative_path: str) -> str:
    path = (PROJECT_ROOT / relative_path).resolve()

    if not str(path).startswith(str(PROJECT_ROOT)):
        return "ERROR: Access outside project directory denied."

    if not path.exists():
        return "ERROR: File does not exist."

    if path.stat().st_size > MAX_FILE_SIZE:
        return "ERROR: File too large."

    return path.read_text(errors="replace")


def ask_agent(user_input: str) -> str:
    messages.append({
        "role": "user",
        "content": user_input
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
    print("\nLocal Agent V3 — Safe Tools")
    print("Commands:")
    print("  /read <file>")
    print("  /exit")
    print()

    while True:
        user_input = input("You> ").strip()

        if user_input in {"exit", "quit", "/exit"}:
            break

        if user_input.startswith("/read "):
            file_name = user_input[len("/read "):].strip()

            print(f"\n[Reading file: {file_name}]")

            content = safe_read_file(file_name)

            prompt = f"""
Analyze this file carefully.

FILE: {file_name}

CONTENT:
{content}
"""

            start = time.perf_counter()

            answer = ask_agent(prompt)

            elapsed = time.perf_counter() - start

            print("\nAgent>\n")
            print(answer)

            print(f"\n[Response generated in {elapsed:.2f} seconds]\n")

            continue

        start = time.perf_counter()

        answer = ask_agent(user_input)

        elapsed = time.perf_counter() - start

        print("\nAgent>\n")
        print(answer)

        print(f"\n[Response generated in {elapsed:.2f} seconds]\n")


if __name__ == "__main__":
    main()
