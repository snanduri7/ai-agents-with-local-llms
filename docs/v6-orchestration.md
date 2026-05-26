# V6 — Tool Orchestration

## Goal

V6 introduces:

- multi-step orchestration
- MCP tool workflows
- repository-aware planning
- evidence aggregation
- repo-level engineering analysis

This is the first step toward modern orchestrating AI agents.

---

# What This Example Demonstrates

The orchestrator agent can:

1. connect to MCP server
2. call MCP tools
3. summarize repository
4. identify important files
5. read important files
6. aggregate evidence
7. perform engineering reasoning
8. generate architecture analysis

---

# Architecture Flow

```text
User
  ↓
Orchestrator Agent
  ↓
MCP Tool Calls
  ↓
Repository Evidence
  ↓
LLM Reasoning
  ↓
Final Engineering Analysis
```

---

# Prerequisites

## 1. Python virtual environment

```bash
python3 -m venv venv
source venv/bin/activate
```

---

## 2. Install dependencies

```bash
pip install -r requirements.txt
```

---

## 3. Install Ollama models

```bash
ollama pull qwen3-coder:30b
```

Recommended additional models:

```bash
ollama pull qwen3.6:35b
ollama pull deepseek-r1:32b
ollama pull gemma4:e4b
```

---

## 4. Start Ollama

Verify:

```bash
ollama ps
```

---

# Running V6 Orchestration

IMPORTANT:

This workflow requires TWO TERMINALS.

---

# TERMINAL 1 — Start MCP Server

Go to repository root:

```bash
cd ~/WorkingDirectory/AI/local-ai-agents
```

Enable tracing:

```bash
export AGENT_TRACE=true
```

Start MCP server:

```bash
python mcp/project_tools_server.py
```

Expected:

```text
Starting MCP server 'ProjectTools'
http://127.0.0.1:8000/sse
```

Leave this terminal running.

---

# TERMINAL 2 — Start Orchestrator Agent

Go INSIDE a real project repository.

Example:

```bash
cd ~/WorkingDirectory/my-project
```

Activate virtual environment:

```bash
source ~/WorkingDirectory/AI/local-ai-agents/venv/bin/activate
```

Enable tracing:

```bash
export AGENT_TRACE=true
```

Run orchestrator:

```bash
python ~/WorkingDirectory/AI/local-ai-agents/agents/local_agent_v6_orchestrator.py
```

---

# Running Analysis

Inside the orchestrator:

```text
/analyze-repo
```

---

# What Happens Internally

The orchestrator performs:

## STEP 1

Calls MCP tool:

```text
summarize_repository()
```

---

## STEP 2

LLM identifies important files.

---

## STEP 3

Calls MCP tool:

```text
read_project_file()
```

for selected files.

---

## STEP 4

Aggregates evidence.

---

## STEP 5

Performs repo-level engineering reasoning.

---

## STEP 6

Generates final engineering analysis.

---

# Example Trace Logs

## Client

```text
STEP-1 MCP TOOL CALL
STEP-2 MCP RESULT
STEP-3 PLANNING
STEP-4 PLAN CREATED
STEP-5 MCP TOOL CALL
STEP-6 MCP RESULT
STEP-6 LLM REASONING
```

---

## Server

```text
STEP-4 SERVER EXECUTES TOOL
STEP-5 SERVER RETURNS RESULT
```

---

# Expected Capabilities

The orchestrator can identify:

- probable architecture
- technology stack
- operational risks
- scalability concerns
- repo structure
- production observations

---

# Safety Model

This version is intentionally:

## READ-ONLY

The orchestrator:

- cannot modify files
- cannot execute shell commands
- cannot commit code
- cannot autonomously change repositories

This is deliberate.

---

# Troubleshooting

## MCP Server 404

Expected behavior:

```text
http://127.0.0.1:8000/
```

returns:

```text
404 Not Found
```

Use:

```text
http://127.0.0.1:8000/sse
```

instead.

---

## Slow Responses

Recommended Ollama settings:

```bash
launchctl setenv OLLAMA_CONTEXT_LENGTH 4096
launchctl setenv OLLAMA_KEEP_ALIVE 30m
launchctl setenv OLLAMA_NUM_PARALLEL 1
```

Restart Ollama afterward.

---

# Important Learning

This example demonstrates:

```text
structured orchestration
```

NOT:

```text
magic autonomous AI
```

This distinction is fundamental to modern AI engineering.
