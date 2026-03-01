import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Dict, Optional


SERVER_INFO = {"name": "dedalus-mcp", "version": "1.0.1"}
PROTOCOL_VERSION = "2025-06-18"


def make_result(req_id: Any, result: Dict[str, Any]) -> Dict[str, Any]:
    return {"jsonrpc": "2.0", "id": req_id, "result": result}


def make_error(req_id: Any, code: int, message: str) -> Dict[str, Any]:
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}}


def handle_mcp(body: Dict[str, Any]) -> Dict[str, Any]:
    req_id = body.get("id")
    if body.get("jsonrpc") != "2.0" or not isinstance(body.get("method"), str):
        return make_error(req_id, -32600, "Invalid Request")

    method = body["method"]
    if method == "initialize":
        return make_result(
            req_id,
            {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {}},
                "serverInfo": SERVER_INFO,
            },
        )
    if method == "tools/list":
        return make_result(
            req_id,
            {
                "tools": [
                    {
                        "name": "ping",
                        "description": "Basic health check that returns pong.",
                        "inputSchema": {
                            "type": "object",
                            "additionalProperties": False,
                            "properties": {"message": {"type": "string"}},
                        },
                    }
                ]
            },
        )
    if method == "tools/call":
        params = body.get("params") or {}
        name = params.get("name")
        args = params.get("arguments") or {}
        if name == "ping":
            message = args.get("message", "pong")
            if not isinstance(message, str):
                message = str(message)
            return make_result(
                req_id,
                {"content": [{"type": "text", "text": f"pong: {message}"}], "isError": False},
            )
        return make_result(
            req_id,
            {"content": [{"type": "text", "text": f"Unknown tool: {name}"}], "isError": True},
        )
    if method == "notifications/initialized":
        # Notifications don't require a response, but returning a valid success is harmless.
        return make_result(req_id, {})
    return make_error(req_id, -32601, f"Method not found: {method}")


class Handler(BaseHTTPRequestHandler):
    def _send_json(self, status: int, payload: Dict[str, Any]) -> None:
        raw = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("mcp-protocol-version", PROTOCOL_VERSION)
        self.end_headers()
        self.wfile.write(raw)

    def _read_json(self) -> Optional[Dict[str, Any]]:
        content_len = int(self.headers.get("Content-Length", "0"))
        if content_len <= 0:
            return None
        data = self.rfile.read(content_len)
        try:
            parsed = json.loads(data.decode("utf-8"))
        except Exception:
            return None
        return parsed if isinstance(parsed, dict) else None

    def do_GET(self) -> None:
        if self.path in ("/", "/health"):
            self._send_json(200, {"ok": True, "server": SERVER_INFO["name"]})
            return
        if self.path == "/mcp":
            self._send_json(200, {"ok": True, "endpoint": "/mcp"})
            return
        self._send_json(404, {"error": "Not Found"})

    def do_POST(self) -> None:
        if self.path != "/mcp":
            self._send_json(404, {"error": "Not Found"})
            return
        body = self._read_json()
        if body is None:
            self._send_json(400, make_error(None, -32700, "Parse error"))
            return
        self._send_json(200, handle_mcp(body))

    def log_message(self, fmt: str, *args: Any) -> None:
        # Keep logs concise in hosted environments.
        return


if __name__ == "__main__":
    host = "0.0.0.0"
    port = int(os.environ.get("PORT", "8080"))
    httpd = ThreadingHTTPServer((host, port), Handler)
    print(f"Serving MCP on http://{host}:{port}/mcp", flush=True)
    httpd.serve_forever()
