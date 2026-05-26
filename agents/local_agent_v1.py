"""
===============================================================================
LOCAL AGENT V1
===============================================================================

WHAT ARE WE LEARNING?
---------------------
This is the first step in learning local AI agents.

This file teaches:
1. How to connect Python to local Ollama models
2. How to call multiple local LLMs
3. How to route requests to different models
4. Basic "agent-like" decision making

CORE CONCEPT:
-------------
This is a ROUTER AGENT.

The agent:
- receives user input
- analyzes the task
- selects the best local model
- sends the request to that model
- returns the response

ARCHITECTURE:
-------------
User Input
    ↓
choose_model()
    ↓
Selected Local Model
    ↓
Ollama API
    ↓
LLM Response
    ↓
User

MODELS USED:
------------
gemma4:e4b
    → fast utility tasks

qwen3-coder:30b
    → coding tasks

deepseek-r1:32b
    → debugging / root cause analysis

qwen3.6:35b
    → architecture / system design

IMPORTANT LIMITATIONS:
----------------------
This version:
- has NO memory
- has NO filesystem access
- has NO tools
- has NO repo awareness
- cannot execute commands
- forgets conversation after each prompt

This is intentionally SIMPLE.

WHY THIS MATTERS:
-----------------
Modern AI systems are NOT a single giant model.

They are usually:
- routers
- planners
- tool users
- orchestrators

This file teaches the FIRST building block:
MODEL ROUTING.

NEXT STEP:
----------
local_agent_v2.py

In V2 we will add:
- conversation memory
- stateful interactions
- bounded history
- continuity across prompts

===============================================================================
"""
from openai import OpenAI
import time

OLLAMA_URL = "http://localhost:11434/v1"

MODELS = {
    "fast": "gemma4:e4b",
    "coding": "qwen3-coder:30b",
    "debug": "deepseek-r1:32b",
    "architecture": "qwen3.6:35b",
}

client = OpenAI(
    base_url=OLLAMA_URL,
    api_key="ollama",
)


def choose_model(user_input: str) -> str:
    text = user_input.lower()

    if any(word in text for word in ["error", "exception", "stacktrace", "log", "root cause", "debug"]):
        return MODELS["debug"]

    if any(word in text for word in ["code", "python", "java", "script", "function", "class", "refactor"]):
        return MODELS["coding"]

    if any(word in text for word in ["architecture", "design", "adr", "system", "microservice"]):
        return MODELS["architecture"]

    return MODELS["fast"]


def ask_model(model: str, user_input: str) -> str:
    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "system",
                "content": """
You are a local engineering assistant.

Rules:
- Be practical.
- Prefer production-grade answers.
- Do not invent commands or APIs.
- If unsure, say what needs verification.
- Do not modify files or run commands.
""",
            },
            {
                "role": "user",
                "content": user_input,
            },
        ],
        temperature=0.1,
        extra_body={
            "options": {
                "num_ctx": 8192
            }
        },
    )

    return response.choices[0].message.content


def main() -> None:
    print("\nLocal Agent v1 started.")
    print("Type your request. Type 'exit' to quit.\n")

    while True:
        user_input = input("You> ").strip()

        if user_input.lower() in {"exit", "quit"}:
            print("Exiting.")
            break

        if not user_input:
            continue

        model = choose_model(user_input)
        print(f"\n[Agent selected model: {model}]\n")
        start_time = time.perf_counter()

        answer = ask_model(model, user_input)
        end_time = time.perf_counter()
        elapsed = end_time - start_time

        print("Agent>\n")
        print(answer)
        print("\n" + "-" * 80 + "\n")
        print(f"\n[Response generated in {elapsed:.2f} seconds]")


if __name__ == "__main__":
    main()
