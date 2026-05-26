# local-ai-agents — Repository Blueprint

## Goal

Create a GitHub-ready learning repository that:

- teaches local AI agents step-by-step
- teaches MCP architecture progressively
- teaches repo workflows and orchestration
- behaves like a professional engineering learning lab
- provides a menu-driven launcher experience
- helps users execute examples safely
- documents every concept clearly

---

# Final Repository Structure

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
│   ├── local_agent_v1.py
│   ├── local_agent_v2.py
│   ├── local_agent_v3_tools.py
│   ├── local_agent_v4_repo.py
│   ├── local_agent_v5_mcp.py
│   └── local_agent_v6_orchestrator.py
│
├── mcp/
│   ├── project_tools_server.py
│   └── README.md
│
├── docs/
│   ├── architecture.md
│   ├── learning-roadmap.md
│   ├── mcp-explained.md
│   └── safety-guidelines.md
│
├── logs/
│
└── examples/
    └── sample-project/
```

---

# README.md Structure

The README should contain:

## 1. Project Overview

Explain:

- what local agents are
- what MCP is
- what repo workflows are
- why this project exists

---

## 2. Hardware Recommendation

Example:

```text
Recommended:
- Apple Silicon M1/M2/M3
- 32GB+ RAM
- Ollama
- Python 3.11+
```

---

## 3. Recommended Models

```bash
ollama pull qwen3-coder:30b
ollama pull qwen3.6:35b
ollama pull deepseek-r1:32b
ollama pull gemma4:e4b
```

Explain what each model is for.

---

## 4. Python Environment Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

---

## 5. Ollama Performance Settings

```bash
launchctl setenv OLLAMA_CONTEXT_LENGTH 4096
launchctl setenv OLLAMA_KEEP_ALIVE 30m
launchctl setenv OLLAMA_NUM_PARALLEL 1
```

---

## 6. Running Main Menu

```bash
python main.py
```

---

## 7. Learning Roadmap

```text
V1 → routing
V2 → memory
V3 → tools
V4 → repo workflows
V5 → MCP
V6 → orchestration
```

---

# main.py Design

## Goal

The main launcher acts like a:

```text
learning lab shell
```

It should:

- guide setup
- list examples
- explain concepts
- optionally execute examples
- keep the learning path organized

---

# Main Menu Flow

```text
====================================================
LOCAL AI AGENTS LEARNING LAB
====================================================

1. Setup Instructions
2. List Examples
3. MCP Server Instructions
4. Safety Guidelines
5. Exit
```

---

# Example Menu Flow

```text
====================================================
AVAILABLE EXAMPLES
====================================================

1. local_agent_v1.py
2. local_agent_v2.py
3. local_agent_v3_tools.py
4. local_agent_v4_repo.py
5. local_agent_v5_mcp.py
6. local_agent_v6_orchestrator.py
7. Back
```

---

# Example Submenu

```text
====================================================
local_agent_v1.py
====================================================

1. What are we learning?
2. Show architecture flow
3. Show run instructions
4. Execute example
5. Back
```

---

# Execution Flow

IMPORTANT:

The launcher should:

## First show instructions

Example:

```text
This example requires:
- Ollama running
- qwen3-coder:30b installed
- Python venv activated

Command:
python agents/local_agent_v1.py
```

Then ask:

```text
Do you want to execute this example now? (y/n)
```

If user says:

```text
y
```

Then use:

```python
subprocess.run(...)
```

---

# Recommended main.py Architecture

## Modules

```python
show_setup_instructions()
show_examples()
show_example_details()
execute_example()
show_safety_guidelines()
```

---

# Recommended Example Metadata Structure

Use a dictionary.

Example:

```python
EXAMPLES = {
    "1": {
        "name": "local_agent_v1.py",
        "path": "agents/local_agent_v1.py",
        "learning": "Model routing and local agent basics",
        "architecture": "User -> Router -> Model -> Response",
        "requirements": [
            "Ollama running",
            "qwen3-coder:30b installed"
        ]
    }
}
```

This makes the system:

- extensible
- maintainable
- GitHub-friendly

---

# Recommended main.py Features

## 1. Colored Console Output

Use:

```python
rich
```

Install:

```bash
pip install rich
```

This dramatically improves usability.

---

## 2. Clear Screen Between Menus

```python
os.system("clear")
```

---

## 3. Graceful CTRL+C Handling

```python
KeyboardInterrupt
```

---

## 4. Detect Missing Models

Example:

```bash
ollama list
```

Validate required models exist.

This is VERY useful.

---

## 5. Detect Ollama Availability

Check:

```text
http://localhost:11434
```

before launching examples.

---

# Recommended Safety Section

The repo should explicitly explain:

## SAFE

- read-only repo inspection
- MCP learning
- tool orchestration
- local AI workflows

## NOT SAFE YET

- autonomous shell execution
- unrestricted filesystem writes
- autonomous git commits
- unrestricted MCP tools
- internet-connected autonomous agents

This is important professional engineering discipline.

---

# Suggested .gitignore

```text
venv/
__pycache__/
*.pyc
logs/
.env
.idea/
.vscode/
```

---

# Recommended requirements.txt

```text
openai
fastmcp
requests
rich
python-dotenv
```

---

# Future Expansion Roadmap

## Phase 2

Add:

- git tools
- shell tools
- Kubernetes inspection
- Docker inspection
- structured logging
- token metrics
- streaming responses

---

## Phase 3

Add:

- planner agents
- multi-agent workflows
- autonomous debugging
- safe code generation
- repo indexing
- vector search

---

## Phase 4

Add:

- LangGraph
- OpenTelemetry
- distributed orchestration
- long-term memory
- local RAG
- enterprise integrations

---

# Recommended Philosophy

The repository should teach:

```text
AI engineering as disciplined systems engineering
```

NOT:

```text
hype-driven autonomous AI magic
```

This distinction is extremely important.

The repo should emphasize:

- safety
- observability
- deterministic behavior
- bounded execution
- controlled tool usage
- graceful shutdown
- architecture understanding

That is the professional approach.

