# V7 — Observability & Streaming

## Goal

V7 introduces observability into the local AI agent system.

It builds on V6 orchestration and adds:

- streaming responses
- first-token latency
- prompt token counting
- output token counting
- context window utilization
- MCP tool timing
- LLM timing
- session statistics

This is a major shift from “the agent works” to “the agent is measurable.”

---

# Why V7 Exists

In V6, the agent can orchestrate MCP tools and analyze repositories.

However, V6 has a user experience problem:

```text
User submits request
↓
Nothing appears for a long time
↓
Full response appears at the end
```

This feels slow and sometimes makes the user think the program is hung.

V7 changes this by using:

```python
stream=True
```

Now the response appears token by token.

```text
User submits request
↓
First token appears
↓
More tokens stream continuously
↓
Final response completes
```

This is how modern AI tools feel responsive.

---

# Architecture

```text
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
Session Statistics
```

---

# What V7 Measures

## 1. Requests

Number of LLM calls made during the session.

For `/analyze-repo`, there are usually two LLM calls:

1. planning call
2. final analysis call

---

## 2. Tool Calls

Number of MCP tool calls.

Example tools:

```text
summarize_repository()
read_project_file()
```

---

## 3. Average Tool Time

How long MCP tools take on average.

This helps separate:

```text
Tool latency
```

from:

```text
Model latency
```

---

## 4. Average LLM Time

Average time spent inside model calls.

This includes:

- model processing
- token generation
- streaming completion

---

## 5. First Token Latency

First-token latency measures:

```text
Request sent
↓
First streamed token received
```

This is one of the most important user experience metrics.

Even if the full response takes 60 seconds, the system feels responsive if the first token appears quickly.

---

## 6. Prompt Tokens

Prompt tokens measure how much input was sent to the model.

High prompt tokens usually mean:

- large repository summary
- many file contents
- large files
- verbose instructions

Prompt size directly affects:

- latency
- memory usage
- first-token latency
- laptop temperature
- answer quality

---

## 7. Output Tokens

Output tokens measure how much text the model generated.

---

## 8. Output Tokens / Second

This shows generation throughput.

Example:

```text
Output Tokens / Second: 12.68
```

This is useful for comparing models on the same laptop.

---

## 9. Context Window Utilization

V7 compares prompt tokens against the configured context window.

Example:

```text
Configured Context : 4096
Prompt Tokens      : 3200
Context Usage      : 78.12%
```

This means the prompt used 78% of the configured context.

---

# Important Design Decision

V7 allows prompts larger than the configured context window.

It does NOT block them.

Instead, it reports the condition.

Example:

```text
Configured Context : 4096
Prompt Tokens      : 8000
Context Usage      : 195.31%
WARNING: Prompt exceeds configured context window.
```

This is intentional.

Why?

Because this is a learning lab.

You should be able to observe:

- what happens when prompts become large
- how latency changes
- how first-token latency changes
- whether output quality changes
- whether local machine temperature increases

---

# Why Oversized Prompts Matter

If prompt tokens exceed configured context, the model/runtime may:

- truncate input
- ignore earlier information
- become slower
- produce lower-quality answers
- increase memory pressure
- increase thermal load

V7 makes this visible instead of hiding it.

---

# Commands

```text
/analyze-repo
/stats
/reset-stats
/exit
```

---

# How To Run

## Terminal 1 — Start MCP Server

```bash
cd ~/WorkingDirectory/AI/local-ai-agents
source venv/bin/activate
export AGENT_TRACE=true
python mcp/project_tools_server.py
```

Expected:

```text
Starting MCP server 'ProjectTools'
http://127.0.0.1:8000/sse
```

Leave this terminal running.

---

## Terminal 2 — Start V7 Agent

Go inside a real project repository:

```bash
cd ~/WorkingDirectory/my-project
```

Activate the learning lab virtual environment:

```bash
source ~/WorkingDirectory/AI/local-ai-agents/venv/bin/activate
```

Run V7:

```bash
export AGENT_TRACE=true
python ~/WorkingDirectory/AI/local-ai-agents/agents/local_agent_v7_observability.py
```

---

# Run Repository Analysis

Inside the V7 agent:

```text
/analyze-repo
```

Then:

```text
/stats
```

---

# Example Statistics

```text
============================================================
SESSION STATISTICS
============================================================

Requests                 : 2
Tool Calls               : 6
Average Tool Time        : 0.0451 sec
Average LLM Time         : 28.2243 sec
Average First Token      : 1.3812 sec

TOKEN METRICS
------------------------------------------------------------
Prompt Tokens            : 11082
Output Tokens            : 730
Average Prompt Tokens    : 5541.00
Average Output Tokens    : 365.00
Output Tokens / Second   : 12.68

CONTEXT WINDOW METRICS
------------------------------------------------------------
Configured Context       : 4096
Average Context Usage    : 135.28%
Highest Context Usage    : 201.44%
Largest Prompt Tokens    : 8251
Largest Output Tokens    : 502
Over-Context Prompts     : 1
```

---

# How To Interpret The Metrics

## High Prompt Tokens

If prompt tokens are high, reduce:

- number of selected files
- repository summary size
- file size limit
- prompt verbosity

---

## High First Token Latency

Usually caused by:

- large prompt
- cold model load
- thermal throttling
- context window pressure
- large model

---

## Low Output Tokens / Second

Usually caused by:

- large model
- high temperature
- thermal throttling
- CPU/GPU pressure
- large context

---

## High Context Usage

If context usage is above 85%, be careful.

If context usage exceeds 100%, the prompt is larger than configured context.

That may still run, but the runtime may truncate or compress behavior internally.

---

# Recommended Tuning

For faster local runs:

## Reduce files inspected

In V7:

```python
MAX_FILES_TO_INSPECT = 3
```

## Reduce context window

For cooler runs:

```bash
launchctl setenv OLLAMA_CONTEXT_LENGTH 4096
```

For more context:

```bash
launchctl setenv OLLAMA_CONTEXT_LENGTH 8192
```

Restart Ollama after changing environment variables.

---

# What V7 Can Do

V7 can:

- orchestrate MCP tools
- read repository structure
- inspect important files
- stream model responses
- show token metrics
- show context metrics
- show timing metrics

---

# What V7 Cannot Do

V7 cannot:

- modify files
- execute shell commands
- commit code
- inspect Git history
- generate pull requests
- use vector search
- run autonomous changes

---

# Security Model

V7 is read-only.

The MCP server should also remain read-only.

This is deliberate.

---

# Industry Relevance

Production AI systems track:

- model latency
- tool latency
- first-token latency
- token throughput
- context utilization
- error rates

V7 introduces the same ideas in a local learning environment.

---

# Next Version

V8 introduces Git-aware workflows.

The agent will begin understanding:

- branches
- commits
- diffs
- change history
- repository evolution
