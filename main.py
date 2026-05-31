import os
import subprocess
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

console = Console()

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
    },
    "2": {
        "name": "local_agent_v2.py",
        "path": "agents/local_agent_v2.py",
        "learning": "Memory and stateful AI interactions",
        "architecture": "User -> Memory -> Router -> Model -> Response",
        "requirements": [
            "Ollama running",
            "qwen3-coder:30b installed"
        ]
    },
    "3": {
        "name": "local_agent_v3_tools.py",
        "path": "agents/local_agent_v3_tools.py",
        "learning": "Safe tool usage and file reading",
        "architecture": "User -> Agent -> Tools -> Model",
        "requirements": [
            "Ollama running",
            "Project files available"
        ]
    },
    "4": {
        "name": "local_agent_v4_repo.py",
        "path": "agents/local_agent_v4_repo.py",
        "learning": "Repository-aware workflows",
        "architecture": "User -> Repo Tools -> Analysis -> Model",
        "requirements": [
            "Run inside a project repository"
        ]
    },
    "5": {
        "name": "local_agent_v5_mcp.py",
        "path": "agents/local_agent_v5_mcp.py",
        "learning": "MCP client integration",
        "architecture": "Client -> MCP -> Tools -> Model",
        "requirements": [
            "MCP server running"
        ]
    },
    "6": {
        "name": "local_agent_v6_orchestrator.py",
        "path": "agents/local_agent_v6_orchestrator.py",
        "learning": "Tool orchestration",
        "architecture": "Planner -> Multiple Tools -> Aggregation -> Model",
        "requirements": [
            "MCP server running",
            "Project repository available"
        ]
    },
    "7": {
        "name": "local_agent_v7_observability.py",
        "path": "agents/local_agent_v7_observability.py",
        "learning": "Streaming, observability, token metrics, and context-window analysis",
        "architecture": "User -> Orchestrator -> MCP Tools -> Metrics Collector -> Streaming LLM",
        "requirements": [
            "MCP server running",
            "qwen3-coder:30b installed",
            "transformers installed",
            "Qwen tokenizer available"
        ]  
    }
}


def clear_screen():
    os.system("clear")


def show_setup_instructions():
    clear_screen()

    console.print(Panel.fit(
        """
1. Create Python virtual environment

python3 -m venv venv

2. Activate virtual environment

source venv/bin/activate

3. Install dependencies

pip install -r requirements.txt

4. Install Ollama models

ollama pull qwen3-coder:30b
ollama pull qwen3.6:35b
ollama pull deepseek-r1:32b
ollama pull gemma4:e4b

5. Recommended Ollama settings

launchctl setenv OLLAMA_CONTEXT_LENGTH 4096
launchctl setenv OLLAMA_KEEP_ALIVE 30m
launchctl setenv OLLAMA_NUM_PARALLEL 1

Restart Ollama afterward.
        """,
        title="Setup Instructions"
    ))

    input("\nPress Enter to continue...")


def execute_example(path: str):
    console.print(f"\nRecommended command:\n")
    console.print(f"python {path}\n", style="bold green")

    choice = input("Do you want to execute this example now? (y/n): ").strip().lower()

    if choice == "y":
        subprocess.run(["python", path])


def show_example_menu(example_id: str):
    example = EXAMPLES[example_id]

    while True:
        clear_screen()

        console.print(Panel.fit(
            f"""
1. What are we learning?
2. Show architecture
3. Show requirements
4. Execute example
5. Back
            """,
            title=example["name"]
        ))

        choice = input("\nSelect option: ").strip()

        if choice == "1":
            console.print(f"\n{example['learning']}\n", style="bold cyan")
            input("Press Enter to continue...")

        elif choice == "2":
            console.print(f"\n{example['architecture']}\n", style="bold yellow")
            input("Press Enter to continue...")

        elif choice == "3":
            console.print("\nRequirements:\n", style="bold magenta")

            for req in example["requirements"]:
                console.print(f"- {req}")

            input("\nPress Enter to continue...")

        elif choice == "4":
            execute_example(example["path"])

        elif choice == "5":
            break


def show_examples():
    while True:
        clear_screen()

        table = Table(title="Available Examples")

        table.add_column("Option")
        table.add_column("Example")
        table.add_column("Topic")

        for key, value in EXAMPLES.items():
            table.add_row(key, value["name"], value["learning"])

        table.add_row("8", "Back", "Return to main menu")

        console.print(table)

        choice = input("\nSelect example: ").strip()

        if choice == "8":
            break

        if choice in EXAMPLES:
            show_example_menu(choice)


def show_mcp_instructions():
    clear_screen()

    console.print(Panel.fit(
        """
Start MCP Server:

python mcp/project_tools_server.py

Expected:

http://127.0.0.1:8000/sse

Then run:

python agents/local_agent_v5_mcp.py
        """,
        title="MCP Instructions"
    ))

    input("\nPress Enter to continue...")


def show_safety_guidelines():
    clear_screen()

    console.print(Panel.fit(
        """
SAFE:
- Read-only repo inspection
- MCP learning
- Tool orchestration
- Local AI workflows

NOT SAFE YET:
- Autonomous shell execution
- Unrestricted filesystem writes
- Autonomous git commits
- Internet-connected autonomous agents
        """,
        title="Safety Guidelines"
    ))

    input("\nPress Enter to continue...")

def show_v6_guide():
    clear_screen()
    guide_path = "docs/v6-orchestration.md"

    if not os.path.exists(guide_path):
        console.print(
            f"\nGuide not found: {guide_path}\n",
            style="bold red"
        )
        input("Press Enter to continue...")
        return

    with open(guide_path, "r") as file:
        content = file.read()
    console.print(content)
    input("\nPress Enter to continue...")

def main():
    while True:
        clear_screen()

        console.print(Panel.fit(
            """
1. Setup Instructions
2. List Examples
3. MCP Server Instructions
4. V6 Orchestration Guide
5. Safety Guidelines
6. Exit
            """,
            title="LOCAL AI AGENTS LEARNING LAB"
        ))

        choice = input("\nSelect option: ").strip()

        if choice == "1":
            show_setup_instructions()

        elif choice == "2":
            show_examples()

        elif choice == "3":
            show_mcp_instructions()

        elif choice == "4":
            show_v6_guide()

        elif choice == "5":
            show_safety_guidelines()

        elif choice == "6":
            break


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nExiting gracefully...")
