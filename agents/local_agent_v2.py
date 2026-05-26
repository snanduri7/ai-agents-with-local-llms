"""
===============================================================================
LOCAL AGENT V2
===============================================================================

WHAT ARE WE LEARNING?
---------------------
This step introduces MEMORY and STATEFUL interaction.

This file teaches:
1. Conversation memory
2. Stateful AI interactions
3. Maintaining context across prompts
4. Bounded conversation history
5. Multi-step engineering workflows

CORE CONCEPT:
-------------
This is a STATEFUL ROUTER AGENT.

Unlike V1:
- the agent now remembers previous conversation
- context flows across prompts
- workflows become continuous

This is the beginning of REAL AI agents.

ARCHITECTURE:
-------------
User Input
    ↓
Conversation History
    ↓
choose_model()
    ↓
Selected Local Model
    ↓
Ollama API
    ↓
Updated Conversation State
    ↓
User

NEW CAPABILITIES:
-----------------
The agent can now:
- remember previous requests
- continue coding sessions
- refine earlier answers
- evolve architecture discussions
- maintain debugging continuity

EXAMPLES:
---------
Prompt 1:
    "Write a Python log parser"

Prompt 2:
    "Now add structured logging"

Prompt 3:
    "Now convert it to Java"

The agent remembers prior context.

IMPORTANT ENGINEERING CONCEPT:
------------------------------
Agents become powerful when they combine:

LLM
+ memory
+ tools
+ orchestration
+ constraints

Memory is the SECOND major building block.

IMPORTANT LIMITATIONS:
----------------------
This version still:
- has NO filesystem access
- has NO repo awareness
- has NO tool execution
- has NO shell execution
- has NO MCP integration
- cannot inspect local files

Conversation memory is also LIMITED:
- history is intentionally bounded
- prevents excessive RAM growth
- prevents huge context windows

WHY THIS MATTERS:
-----------------
Without memory:
    stateless chatbot

With memory:
    stateful workflow assistant

This is how coding assistants maintain continuity.

NEXT STEP:
----------
Next we will build:
- safe local tools
- filesystem readers
- repo inspection
- controlled tool execution

That is where MCP becomes meaningful.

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

MAX_HISTORY = 12

client = OpenAI(
    base_url=OLLAMA_URL,
    api_key="ollama",
)

conversation_history = [
    {
        "role": "system",
        "content": """
You are a senior local engineering assistant.

Rules:
- Give production-grade answers.
- Be practical and concise.
- Never invent APIs or commands.
- Explain risks when relevant.
- Prefer safe automation.
- Maintain context across conversation.
""",
    }
]


def choose_model(user_input: str) -> str:
    text = user_input.lower()

    if any(word in text for word in [
        "error", "exception", "stacktrace",
        "log", "root cause", "debug"
    ]):
        return MODELS["debug"]

    if any(word in text for word in [
        "architecture", "design", "microservice",
        "adr", "distributed", "scaling"
    ]):
        return MODELS["architecture"]

    if any(word in text for word in [
        "code", "python", "java",
        "script", "function", "class",
        "refactor"
    ]):
        return MODELS["coding"]

    return MODELS["fast"]


def trim_history() -> None:
    global conversation_history

    if len(conversation_history) > MAX_HISTORY:
        conversation_history = (
            [conversation_history[0]]
            + conversation_history[-(MAX_HISTORY - 1):]
        )


def ask_model(model: str) -> str:
    response = client.chat.completions.create(
        model=model,
        messages=conversation_history,
        max_tokens=1200,
        temperature=0.1,
        extra_body={
            "options": {
                "num_ctx": 4096,
                "top_k": 20
            }
        },
    )

    return response.choices[0].message.content


def main() -> None:
    print("\nLocal Agent v2 started.")
    print("Memory enabled.")
    print("Commands:")
    print("  /history  -> show history")
    print("  /clear    -> clear history")
    print("  /exit     -> quit")
    print()

    while True:
        user_input = input("You> ").strip()

        if user_input in {"/exit", "exit", "quit"}:
            print("Exiting.")
            break

        if user_input == "/clear":
            global conversation_history

            conversation_history = [conversation_history[0]]

            print("Conversation history cleared.\n")
            continue

        if user_input == "/history":
            print("\nConversation History:\n")

            for msg in conversation_history:
                print(f"{msg['role'].upper()}:")
                print(msg["content"])
                print()

            continue

        if not user_input:
            continue

        model = choose_model(user_input)

        print(f"\n[Selected Model: {model}]\n")

        conversation_history.append({
            "role": "user",
            "content": user_input
        })

        trim_history()

        try:
            start_time = time.perf_counter()
            answer = ask_model(model)
            end_time = time.perf_counter()
            elapsed = end_time - start_time
            conversation_history.append({
                "role": "assistant",
                "content": answer
            })

            trim_history()

            print("Agent>\n")
            print(answer)
            print("\n" + "-" * 80 + "\n")
            print(f"\n[Response generated in {elapsed:.2f} seconds]")

        except KeyboardInterrupt:
            print("\nInterrupted.")
            break

        except Exception as exc:
            print(f"\nERROR: {exc}\n")


if __name__ == "__main__":
    main()
