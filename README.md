# dedalus-mcp

Minimal Dedalus-compatible MCP server.

## Files required by Dedalus
- `main.py` (entrypoint)
- `pyproject.toml` (dependencies)

## Local run
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -U pip
pip install -e .
python main.py
```

## Deploy to Dedalus (fastest path)
1. Push this repo to GitHub.
2. Open `https://www.dedaluslabs.ai` -> Dashboard.
3. Click `Add Server`.
4. Select the GitHub repo.
5. Set env vars (if needed), then click `Deploy`.
6. Optional: click `Publish` to list on marketplace.

## Important
Set your deployment slug to `dedalus-mcp` so it matches `MCPServer("dedalus-mcp")` in `main.py`.
