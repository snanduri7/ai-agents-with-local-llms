"""
===============================================================================
LOCAL AGENT V7 — OBSERVABILITY, STREAMING & CONTEXT METRICS
===============================================================================

WHAT IS THIS FILE?
------------------
This file implements V7 of the Local AI Agents Learning Lab.

V7 builds on V6 orchestration and adds:

1. Streaming LLM responses
2. First-token latency measurement
3. Model response timing
4. MCP tool timing
5. Prompt token counting
6. Output token counting
7. Context window utilization metrics
8. Oversized prompt visibility
9. Session-level statistics

WHY THIS VERSION EXISTS
-----------------------
In V6, the agent could orchestrate MCP tools and analyze a repository.

But V6 had a major limitation:

    The user had to wait until the full model response was generated.

That made the system feel slow or even hung.

V7 changes that by enabling:

    stream=True

This means tokens are printed as soon as the model generates them.

V7 also adds observability so we can answer:

- How large was the prompt?
- How many output tokens were generated?
- How much of the context window was used?
- Did the prompt exceed the configured context window?
- How long did the first token take?
- How long did MCP tools take?
- How many tokens per second did the model generate?

WHAT ARE WE LEARNING?
---------------------
This file teaches:

1. AI observability
2. Streaming response handling
3. First-token latency
4. Context-window pressure
5. Prompt-size impact
6. Token throughput
7. MCP tool timing
8. Session statistics

ARCHITECTURE
------------
User
  ↓
V7 Orchestrator Agent
  ↓
Metrics Collector
  ↓
MCP Client
  ↓
MCP Server
  ↓
Repository Files
  ↓
Evidence Aggregation
  ↓
Streaming LLM Call
  ↓
Live Console Output
  ↓
Session Metrics Dashboard

REQUEST FLOW
------------
When the user runs:

    /analyze-repo

The agent performs:

1. Connect to MCP server
2. Call summarize_repository()
3. Count planning prompt tokens
4. Ask LLM to select important files
5. Stream planning response
6. Read selected files using MCP read_project_file()
7. Build final analysis prompt
8. Count final prompt tokens
9. Stream final response
10. Collect metrics
11. Show stats on demand

KEY TECHNICAL CONCEPTS
----------------------

1. stream=True
   Enables token-by-token output.

2. First Token Latency
   Measures how long it takes before the first streamed token appears.

3. Prompt Tokens
   Measures how much input is sent to the model.

4. Output Tokens
   Measures how much text the model generated.

5. Context Utilization
   Measures prompt size against configured context window.

6. Oversized Prompt Detection
   This file intentionally allows prompts larger than the configured context
   window, but clearly reports that condition.

IMPORTANT DESIGN DECISION
-------------------------
This program DOES NOT block prompts larger than the configured context window.

Instead, it allows them and reports their impact.

Reason:
-------
This is a learning lab.

The user should be able to see:

- prompt size
- context utilization
- over-context warning
- latency impact
- first-token delay
- token throughput impact

This teaches why large prompts slow down local LLM systems.

WHAT THIS FILE CAN DO
---------------------
- Connect to an MCP server
- Call MCP tools
- Analyze repository structure
- Read important files
- Stream LLM responses
- Count model-specific tokens
- Measure latency
- Show session statistics

WHAT THIS FILE CANNOT DO
------------------------
- It cannot modify files
- It cannot execute shell commands
- It cannot commit to Git
- It cannot edit repositories
- It cannot run autonomous code changes
- It cannot guarantee exact Ollama internal token accounting

TOKEN COUNTING NOTE
-------------------
This file uses the upstream Qwen tokenizer:

    Qwen/Qwen3-Coder-30B-A3B-Instruct

This gives model-specific token counting for qwen3-coder:30b.

This is better than counting streamed chunks.

However, this is still external tokenizer accounting, not internal Ollama
runtime accounting.

SECURITY MODEL
--------------
This version is READ-ONLY.

All repository access happens through MCP tools.

The MCP server should also be read-only.

OBSERVABILITY METRICS
---------------------
The /stats command shows:

- Requests
- Tool Calls
- Average Tool Time
- Average LLM Time
- Average First Token Latency
- Prompt Tokens
- Output Tokens
- Output Tokens / Second
- Configured Context Window
- Average Context Utilization
- Highest Context Utilization
- Largest Prompt
- Largest Output
- Over-Context Prompt Count
- Models Used

HOW TO RUN
----------
Terminal 1:

    cd ~/WorkingDirectory/AI/local-ai-agents
    source venv/bin/activate
    export AGENT_TRACE=true
    python mcp/project_tools_server.py

Terminal 2:

    cd ~/WorkingDirectory/my-project
    source ~/WorkingDirectory/AI/local-ai-agents/venv/bin/activate
    export AGENT_TRACE=true
    python ~/WorkingDirectory/AI/local-ai-agents/agents/local_agent_v7_observability.py

Then:

    /analyze-repo
    /stats

EXPECTED OUTPUT
---------------
The model response streams live.

After running /stats, you should see metrics such as:

    Prompt Tokens
    Output Tokens
    Output Tokens / Second
    Average First Token
    Context Utilization
    Over-Context Prompt Count

INDUSTRY RELEVANCE
------------------
This is the foundation of production AI observability.

Enterprise AI systems track:

- latency
- tool timing
- first-token latency
- context usage
- token throughput
- model usage

NEXT VERSION
------------
V8 will introduce Git-aware workflows:

- branches
- commits
- diffs
- repository history
- change analysis

===============================================================================
"""

import asyncio
import logging
import os
import time
from dataclasses import dataclass

from fastmcp import Client
from openai import OpenAI
from transformers import AutoTokenizer


# =============================================================================
# CONFIGURATION
# =============================================================================

OLLAMA_URL = "http://localhost:11434/v1"
MCP_URL = "http://127.0.0.1:8000/sse"

MODEL = "qwen3-coder:30b"
TOKENIZER_MODEL = "Qwen/Qwen3-Coder-30B-A3B-Instruct"

CONFIGURED_CONTEXT_WINDOW = int(
    os.getenv("OLLAMA_CONTEXT_LENGTH", "4096")
)

MAX_OUTPUT_TOKENS = 1500
MAX_FILES_TO_INSPECT = 5

TRACE_ENABLED = os.getenv("AGENT_TRACE", "false").lower() == "true"


# =============================================================================
# LOGGING
# =============================================================================

logging.basicConfig(
    level=logging.INFO if TRACE_ENABLED else logging.WARNING,
    format="%(asctime)s | %(levelname)s | %(message)s",
)

logger = logging.getLogger("local-agent-v7")


def trace(step: str, message: str) -> None:
    if TRACE_ENABLED:
        logger.info("[%s] %s", step, message)


# =============================================================================
# CLIENTS
# =============================================================================

ollama_client = OpenAI(
    base_url=OLLAMA_URL,
    api_key="ollama",
)

print("\nLoading tokenizer...")
tokenizer = AutoTokenizer.from_pretrained(
    TOKENIZER_MODEL,
    trust_remote_code=True,
)
print("Tokenizer loaded.\n")


# =============================================================================
# TOKEN COUNTING
# =============================================================================

def count_tokens(text: str) -> int:
    if not text:
        return 0

    return len(
        tokenizer.encode(
            text,
            add_special_tokens=False,
        )
    )


# =============================================================================
# METRICS
# =============================================================================

@dataclass
class LlmCallMetrics:
    purpose: str
    prompt_tokens: int
    output_tokens: int
    first_token_latency: float
    total_llm_time: float
    context_utilization_percent: float
    prompt_exceeded_context: bool


class MetricsCollector:

    def __init__(self) -> None:
        self.requests = 0

        self.tool_calls = 0
        self.total_tool_time = 0.0

        self.total_llm_time = 0.0
        self.first_token_latencies = []

        self.total_prompt_tokens = 0
        self.total_output_tokens = 0

        self.largest_prompt_tokens = 0
        self.largest_output_tokens = 0

        self.context_utilizations = []
        self.over_context_prompt_count = 0

        self.models_used = {}

        self.llm_calls = []

    def register_model(self, model: str) -> None:
        self.models_used.setdefault(model, 0)
        self.models_used[model] += 1

    def record_tool_call(self, elapsed: float) -> None:
        self.tool_calls += 1
        self.total_tool_time += elapsed

    def record_llm_call(self, call: LlmCallMetrics) -> None:
        self.requests += 1

        self.total_prompt_tokens += call.prompt_tokens
        self.total_output_tokens += call.output_tokens
        self.total_llm_time += call.total_llm_time

        self.first_token_latencies.append(call.first_token_latency)
        self.context_utilizations.append(call.context_utilization_percent)

        self.largest_prompt_tokens = max(
            self.largest_prompt_tokens,
            call.prompt_tokens,
        )

        self.largest_output_tokens = max(
            self.largest_output_tokens,
            call.output_tokens,
        )

        if call.prompt_exceeded_context:
            self.over_context_prompt_count += 1

        self.llm_calls.append(call)

    def average_tool_time(self) -> float:
        if self.tool_calls == 0:
            return 0.0

        return self.total_tool_time / self.tool_calls

    def average_llm_time(self) -> float:
        if self.requests == 0:
            return 0.0

        return self.total_llm_time / self.requests

    def average_first_token(self) -> float:
        if not self.first_token_latencies:
            return 0.0

        return sum(self.first_token_latencies) / len(
            self.first_token_latencies
        )

    def average_prompt_tokens(self) -> float:
        if self.requests == 0:
            return 0.0

        return self.total_prompt_tokens / self.requests

    def average_output_tokens(self) -> float:
        if self.requests == 0:
            return 0.0

        return self.total_output_tokens / self.requests

    def output_tokens_per_second(self) -> float:
        if self.total_llm_time == 0:
            return 0.0

        return self.total_output_tokens / self.total_llm_time

    def average_context_utilization(self) -> float:
        if not self.context_utilizations:
            return 0.0

        return sum(self.context_utilizations) / len(
            self.context_utilizations
        )

    def highest_context_utilization(self) -> float:
        if not self.context_utilizations:
            return 0.0

        return max(self.context_utilizations)


metrics = MetricsCollector()


# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def extract_tool_text(result) -> str:
    """
    Normalize FastMCP tool responses.

    Depending on FastMCP version and tool return type, tool output can appear in:
    - result.data
    - result.content[0].text
    - string representation

    This helper hides that variation from the rest of the program.
    """

    if hasattr(result, "data") and result.data is not None:
        return str(result.data)

    if hasattr(result, "content") and result.content:
        first = result.content[0]

        if hasattr(first, "text"):
            return first.text

        return str(first)

    return str(result)


def context_utilization(prompt_tokens: int) -> float:
    if CONFIGURED_CONTEXT_WINDOW <= 0:
        return 0.0

    return (prompt_tokens / CONFIGURED_CONTEXT_WINDOW) * 100


def show_prompt_context_report(
    purpose: str,
    prompt_tokens: int,
) -> None:
    utilization = context_utilization(prompt_tokens)

    print("\n" + "-" * 60)
    print(f"PROMPT CONTEXT REPORT — {purpose}")
    print("-" * 60)
    print(f"Configured Context Window : {CONFIGURED_CONTEXT_WINDOW}")
    print(f"Prompt Tokens             : {prompt_tokens}")
    print(f"Context Utilization       : {utilization:.2f}%")

    if prompt_tokens > CONFIGURED_CONTEXT_WINDOW:
        print()
        print("WARNING:")
        print("Prompt tokens exceed configured context window.")
        print("This is allowed in this learning lab, but it may cause:")
        print("- slower first-token latency")
        print("- more memory pressure")
        print("- model-side truncation")
        print("- lower answer quality")
        print("- higher laptop temperature")
    elif utilization >= 85:
        print()
        print("CAUTION:")
        print("Prompt is using most of the configured context window.")
    else:
        print()
        print("OK:")
        print("Prompt is within configured context window.")

    print("-" * 60 + "\n")


# =============================================================================
# STREAMING LLM CALL
# =============================================================================

def ask_llm(
    purpose: str,
    prompt: str,
) -> str:
    """
    Ask the local Ollama model using streaming.

    This function is the heart of V7.

    It:
    - counts prompt tokens
    - reports context utilization
    - starts a streaming model call
    - measures first-token latency
    - prints tokens as they arrive
    - counts output tokens
    - records metrics
    """

    metrics.register_model(MODEL)

    prompt_tokens = count_tokens(prompt)
    utilization = context_utilization(prompt_tokens)
    prompt_exceeded_context = prompt_tokens > CONFIGURED_CONTEXT_WINDOW

    show_prompt_context_report(
        purpose=purpose,
        prompt_tokens=prompt_tokens,
    )

    request_start = time.perf_counter()

    response = ollama_client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": """
You are a senior repository analysis agent.

Rules:
- Use only supplied evidence.
- Never invent repository content.
- Give production-grade engineering analysis.
- Be practical and concise.
- If evidence is missing, say what should be inspected next.
""",
            },
            {
                "role": "user",
                "content": prompt,
            },
        ],
        temperature=0.1,
        max_tokens=MAX_OUTPUT_TOKENS,
        stream=True,
        extra_body={
            "options": {
                "num_ctx": CONFIGURED_CONTEXT_WINDOW,
                "top_k": 20,
            }
        },
    )

    collected_text = []
    first_token_recorded = False
    first_token_latency = 0.0

    print("\nAgent>\n")

    for chunk in response:
        delta = chunk.choices[0].delta.content

        if not delta:
            continue

        if not first_token_recorded:
            first_token_latency = time.perf_counter() - request_start

            print(
                f"\n[First token latency: "
                f"{first_token_latency:.4f} sec]\n"
            )

            trace(
                "FIRST TOKEN",
                f"{purpose}: {first_token_latency:.4f} sec",
            )

            first_token_recorded = True

        print(delta, end="", flush=True)
        collected_text.append(delta)

    print()

    total_llm_time = time.perf_counter() - request_start

    final_text = "".join(collected_text)
    output_tokens = count_tokens(final_text)

    call_metrics = LlmCallMetrics(
        purpose=purpose,
        prompt_tokens=prompt_tokens,
        output_tokens=output_tokens,
        first_token_latency=first_token_latency,
        total_llm_time=total_llm_time,
        context_utilization_percent=utilization,
        prompt_exceeded_context=prompt_exceeded_context,
    )

    metrics.record_llm_call(call_metrics)

    print("\n" + "-" * 60)
    print(f"LLM CALL SUMMARY — {purpose}")
    print("-" * 60)
    print(f"Prompt Tokens       : {prompt_tokens}")
    print(f"Output Tokens       : {output_tokens}")
    print(f"First Token Latency : {first_token_latency:.4f} sec")
    print(f"Total LLM Time      : {total_llm_time:.2f} sec")

    if total_llm_time > 0:
        print(
            f"Output Tokens/Sec   : "
            f"{output_tokens / total_llm_time:.2f}"
        )

    print(f"Context Utilization : {utilization:.2f}%")

    if prompt_exceeded_context:
        print("Context Status      : EXCEEDED CONFIGURED CONTEXT")
    else:
        print("Context Status      : WITHIN CONFIGURED CONTEXT")

    print("-" * 60 + "\n")

    return final_text


# =============================================================================
# MCP TOOL CALL WRAPPER
# =============================================================================

async def call_mcp_tool(
    mcp_client: Client,
    tool_name: str,
    arguments: dict,
) -> str:
    """
    Calls an MCP tool and records timing.

    This gives visibility into how much time is spent in tools versus the model.
    """

    trace(
        "MCP TOOL CALL",
        f"{tool_name}({arguments})",
    )

    start = time.perf_counter()

    result = await mcp_client.call_tool(
        tool_name,
        arguments,
    )

    elapsed = time.perf_counter() - start
    metrics.record_tool_call(elapsed)

    trace(
        "MCP TOOL RESULT",
        f"{tool_name} completed in {elapsed:.4f} sec",
    )

    return extract_tool_text(result)


# =============================================================================
# REPOSITORY ORCHESTRATION
# =============================================================================

async def analyze_repository() -> None:
    """
    Main V7 orchestration workflow.

    This is similar to V6, but now every major stage is observable.
    """

    async with Client(MCP_URL) as mcp_client:

        orchestration_start = time.perf_counter()

        print("\nStarting repository analysis...\n")

        # ---------------------------------------------------------------------
        # STEP 1 — GET REPOSITORY SUMMARY
        # ---------------------------------------------------------------------

        repo_summary = await call_mcp_tool(
            mcp_client=mcp_client,
            tool_name="summarize_repository",
            arguments={},
        )

        # ---------------------------------------------------------------------
        # STEP 2 — LLM PLANNING: SELECT IMPORTANT FILES
        # ---------------------------------------------------------------------

        planning_prompt = f"""
Repository structure:

{repo_summary}

Task:
Identify the {MAX_FILES_TO_INSPECT} most important files to inspect for
understanding this repository.

Return only file paths.
One file path per line.
Do not include explanations.
"""

        important_files_response = ask_llm(
            purpose="Planning: select important files",
            prompt=planning_prompt,
        )

        important_files = []

        for line in important_files_response.splitlines():
            line = line.strip()

            if not line:
                continue

            if line.startswith("- "):
                line = line[2:].strip()

            if "/" in line or "." in line:
                important_files.append(line)

        important_files = important_files[:MAX_FILES_TO_INSPECT]

        print("\nSelected files for inspection:\n")

        for file_path in important_files:
            print(f"- {file_path}")

        print()

        # ---------------------------------------------------------------------
        # STEP 3 — READ IMPORTANT FILES
        # ---------------------------------------------------------------------

        collected_evidence = []

        for file_path in important_files:

            file_content = await call_mcp_tool(
                mcp_client=mcp_client,
                tool_name="read_project_file",
                arguments={
                    "relative_path": file_path,
                },
            )

            collected_evidence.append(
                f"""
FILE: {file_path}

CONTENT:
{file_content}
"""
            )

        # ---------------------------------------------------------------------
        # STEP 4 — FINAL ENGINEERING ANALYSIS
        # ---------------------------------------------------------------------

        final_prompt = f"""
You are analyzing a software repository.

REPOSITORY SUMMARY:
{repo_summary}

IMPORTANT FILES ANALYZED:
{chr(10).join(collected_evidence)}

Generate a production-oriented engineering analysis.

Include:
1. probable architecture
2. technology stack
3. major components
4. engineering observations
5. production risks
6. operational concerns
7. scalability concerns
8. missing information
9. recommended next inspection areas

Important:
Use only the provided repository evidence.
Do not invent files, frameworks, or behavior.
"""

        ask_llm(
            purpose="Final repository engineering analysis",
            prompt=final_prompt,
        )

        orchestration_elapsed = time.perf_counter() - orchestration_start

        print(
            f"\n[End-to-end orchestration completed in "
            f"{orchestration_elapsed:.2f} seconds]\n"
        )


# =============================================================================
# STATS
# =============================================================================

def show_stats() -> None:

    print("\n")
    print("=" * 60)
    print("SESSION STATISTICS")
    print("=" * 60)

    print(f"\nRequests                 : {metrics.requests}")
    print(f"Tool Calls               : {metrics.tool_calls}")
    print(f"Average Tool Time        : {metrics.average_tool_time():.4f} sec")
    print(f"Average LLM Time         : {metrics.average_llm_time():.4f} sec")
    print(f"Average First Token      : {metrics.average_first_token():.4f} sec")

    print()
    print("TOKEN METRICS")
    print("-" * 60)
    print(f"Prompt Tokens            : {metrics.total_prompt_tokens}")
    print(f"Output Tokens            : {metrics.total_output_tokens}")
    print(f"Average Prompt Tokens    : {metrics.average_prompt_tokens():.2f}")
    print(f"Average Output Tokens    : {metrics.average_output_tokens():.2f}")
    print(f"Output Tokens / Second   : {metrics.output_tokens_per_second():.2f}")

    print()
    print("CONTEXT WINDOW METRICS")
    print("-" * 60)
    print(f"Configured Context       : {CONFIGURED_CONTEXT_WINDOW}")
    print(f"Average Context Usage    : {metrics.average_context_utilization():.2f}%")
    print(f"Highest Context Usage    : {metrics.highest_context_utilization():.2f}%")
    print(f"Largest Prompt Tokens    : {metrics.largest_prompt_tokens}")
    print(f"Largest Output Tokens    : {metrics.largest_output_tokens}")
    print(f"Over-Context Prompts     : {metrics.over_context_prompt_count}")

    if metrics.over_context_prompt_count > 0:
        print()
        print("WARNING:")
        print("One or more prompts exceeded the configured context window.")
        print("This does not stop execution in V7.")
        print("It is shown so you can observe latency and quality impact.")

    print()
    print("MODELS USED")
    print("-" * 60)

    for model, count in metrics.models_used.items():
        print(f"{model}: {count}")

    if metrics.llm_calls:
        print()
        print("PER-CALL BREAKDOWN")
        print("-" * 60)

        for index, call in enumerate(metrics.llm_calls, start=1):
            print(f"\nCall {index}: {call.purpose}")
            print(f"  Prompt Tokens       : {call.prompt_tokens}")
            print(f"  Output Tokens       : {call.output_tokens}")
            print(f"  First Token Latency : {call.first_token_latency:.4f} sec")
            print(f"  Total LLM Time      : {call.total_llm_time:.4f} sec")
            print(
                f"  Context Usage       : "
                f"{call.context_utilization_percent:.2f}%"
            )
            print(
                f"  Exceeded Context    : "
                f"{call.prompt_exceeded_context}"
            )

    print("\n" + "=" * 60 + "\n")


def reset_stats() -> None:

    global metrics
    metrics = MetricsCollector()

    print("\nStatistics reset.\n")


# =============================================================================
# MAIN LOOP
# =============================================================================

async def main() -> None:

    print("\nLOCAL AGENT V7 — OBSERVABILITY & STREAMING")
    print()
    print("Commands:")
    print("  /analyze-repo")
    print("  /stats")
    print("  /reset-stats")
    print("  /exit")
    print()
    print(f"Model                  : {MODEL}")
    print(f"Tokenizer              : {TOKENIZER_MODEL}")
    print(f"Configured Context     : {CONFIGURED_CONTEXT_WINDOW}")
    print(f"Max Output Tokens      : {MAX_OUTPUT_TOKENS}")
    print()

    while True:

        user_input = input("You> ").strip()

        if user_input in {"exit", "quit", "/exit"}:
            print("\nExiting V7 agent.\n")
            break

        if user_input == "/stats":
            show_stats()
            continue

        if user_input == "/reset-stats":
            reset_stats()
            continue

        if user_input == "/analyze-repo":

            try:
                await analyze_repository()

            except KeyboardInterrupt:
                print("\nInterrupted by user.\n")

            except Exception as exc:
                print(f"\nERROR: {exc}\n")

            continue

        print(
            "\nUnknown command. "
            "Use /analyze-repo, /stats, /reset-stats, or /exit.\n"
        )


if __name__ == "__main__":
    asyncio.run(main())
