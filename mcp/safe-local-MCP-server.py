from fastmcp import FastMCP
from pathlib import Path

mcp = FastMCP("LocalProjectTools")

PROJECT_ROOT = Path("/Users/sriramnanduri/WorkingDirectory").resolve()

def safe_path(relative_path: str) -> Path:
    path = (PROJECT_ROOT / relative_path).resolve()
    if not str(path).startswith(str(PROJECT_ROOT)):
        raise ValueError("Access outside project directory is blocked")
    return path

@mcp.tool
def read_project_file(relative_path: str) -> str:
    """Read a text file from the approved project directory only."""
    path = safe_path(relative_path)

    if not path.exists():
        return f"File not found: {relative_path}"

    if path.stat().st_size > 200_000:
        return "File too large. Please provide a smaller file."

    return path.read_text(encoding="utf-8", errors="replace")

@mcp.tool
def list_project_files(relative_path: str = ".") -> list[str]:
    """List files under the approved project directory only."""
    path = safe_path(relative_path)

    if not path.is_dir():
        return [f"Not a directory: {relative_path}"]

    return [
        str(p.relative_to(PROJECT_ROOT))
        for p in path.iterdir()
        if not p.name.startswith(".")
    ]

if __name__ == "__main__":
    mcp.run()
