# local-ai-agents

> This repository teaches local AI agents progressively using disciplined engineering principles rather than hype-driven autonomous AI workflows.

A professional learning lab for:

- Local AI Agents
- MCP (Model Context Protocol)
- Repo Workflows
- Tool Orchestration
- Safe Automation
- Local LLM Engineering

This repository teaches AI engineering progressively using:

- Ollama
- Python
- MCP
- Local models
- Safe tooling
- Repo-aware workflows

---

# Learning Roadmap

| Version | Topic |
|---|---|
| V1 | Local Agent Basics |
| V2 | Memory + Stateful Agents |
| V3 | Safe Tool Usage |
| V4 | Repo Workflows |
| V5 | MCP Integration |
| V6 | Tool Orchestration |
| V7 | Streaming + Observability |

---

# Recommended Hardware

Recommended:

- Apple Silicon M1/M2/M3
- 32GB+ RAM
- Ollama
- Python 3.11+

Tested on:

- MacBook Pro M1 Max
- 64GB RAM

---

# Recommended Models

```bash
ollama pull qwen3-coder:30b
ollama pull qwen3.6:35b
ollama pull deepseek-r1:32b
ollama pull gemma4:e4b
```

---

# Recommended Model Usage

| Model | Purpose |
|---|---|
| qwen3-coder:30b | Coding + repo reasoning |
| qwen3.6:35b | Architecture + systems thinking |
| deepseek-r1:32b | Debugging + RCA |
| gemma4:e4b | Fast utility tasks |

---

# Python Setup

## Create virtual environment

```bash
python3 -m venv venv
```

## Activate virtual environment

```bash
source venv/bin/activate
```

## Install dependencies

```bash
pip install -r requirements.txt
```

---

# Recommended Ollama Settings

```bash
launchctl setenv OLLAMA_CONTEXT_LENGTH 4096
launchctl setenv OLLAMA_KEEP_ALIVE 30m
launchctl setenv OLLAMA_NUM_PARALLEL 1
launchctl setenv OLLAMA_MAX_LOADED_MODELS 1
```

Restart Ollama afterward.

---

# Run Main Learning Lab

```bash
python main.py
```

---

# Safety Philosophy

This repository intentionally prioritizes:

- safety
- observability
- deterministic behavior
- bounded execution
- read-only workflows initially
- gradual progression into orchestration

This repository DOES NOT encourage:

- unrestricted shell execution
- autonomous repo modification
- uncontrolled agents
- internet-connected autonomous execution

---

# Repository Structure

```text
local-ai-agents/
│
├── README.md
├── requirements.txt
├── main.py
├── setup.sh
├── .gitignore
│
├── agents/
├── mcp/
├── docs/
├── logs/
└── examples/
```

---

# Running MCP Server

```bash
python mcp/project_tools_server.py
```

---

# Running Agent Examples

```bash
python agents/local_agent_v1.py
```

or:

```bash
python main.py
```
## Running V6 Orchestration

See:

```text

docs/v6-orchestration.md

```

for complete setup and execution instructions.

---

# Future Roadmap

## Phase 2

- Git tools
- Shell tools
- Kubernetes inspection
- Docker inspection
- Structured logging
- Token metrics
- Streaming responses

## Phase 3

- Planner agents
- Multi-agent workflows
- Safe automation
- Local RAG
- Vector search

## Phase 4

- LangGraph
- OpenTelemetry
- Distributed orchestration
- Enterprise integrations

---

# Philosophy

This project teaches:

```text
AI engineering as disciplined systems engineering
```

NOT:

```text
AI hype and unsafe autonomous execution
```
