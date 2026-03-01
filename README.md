# dedalus-mcp

Minimal Dedalus-compatible MCP HTTP server.

## What it does
- Exposes MCP endpoint at `/mcp`
- Supports `initialize`, `tools/list`, `tools/call`
- Includes one tool: `ping`

## Local run
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -U pip
pip install -e .
python main.py
```

## Quick test
```bash
curl -s http://localhost:8080/mcp \
  -H 'content-type: application/json' \
  -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}'
```
