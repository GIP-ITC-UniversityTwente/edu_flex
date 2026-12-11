"""Start the EduFlex MCP server over stdio (D26; the server is src/mcp_server.py).

MCP clients run it by file path (any working directory), e.g. for Claude Code:
    claude mcp add eduflex -- <backend>/.venv/Scripts/python.exe <backend>/scripts/mcp_server.py
or from backend/ as a module: python -m scripts.mcp_server
Loads backend/.env (DATABASE_URL, the LLM settings) before `src` reads its configuration.
"""
import sys
from pathlib import Path

from dotenv import load_dotenv

BACKEND = Path(__file__).resolve().parents[1]
if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))  # run by file path: make `src` importable
load_dotenv(BACKEND / ".env")

from src.mcp_server import main  # noqa: E402

if __name__ == "__main__":
    main()
