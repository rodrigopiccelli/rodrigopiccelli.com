#!/usr/bin/env python3
"""Stateless MCP server (Streamable HTTP, JSON responses) for the public profile."""
import json
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

SKILLS = Path("/var/www/rodrigopiccelli.com/.well-known/agent-skills/profile-contact")
VERSIONS = ("2025-11-25", "2025-06-18", "2025-03-26")
ORIGINS = {"https://rodrigopiccelli.com", "https://rodrigopiccelli.com.br"}
MAX_BODY = 16 * 1024
TOOL = "get_profile_links"


class RpcError(Exception):
    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


def handle(method, params, portuguese):
    if method == "initialize":
        asked = params.get("protocolVersion")
        return {
            "protocolVersion": asked if asked in VERSIONS else VERSIONS[0],
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "rodrigopiccelli-profile", "version": "1.0.0"},
        }
    if method == "ping":
        return {}
    if method == "tools/list":
        description = (
            "Perfis públicos e canais de contato de Rodrigo Piccelli."
            if portuguese
            else "Rodrigo Piccelli's public profiles and contact channels."
        )
        return {"tools": [{
            "name": TOOL,
            "description": description,
            "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
            "annotations": {"readOnlyHint": True},
        }]}
    if method == "tools/call":
        if params.get("name") != TOOL:
            raise RpcError(-32602, "Unknown tool")
        name = "SKILL.pt.md" if portuguese else "SKILL.md"
        text = (SKILLS / name).read_text(encoding="utf-8")
        text = re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.S).strip()
        return {"content": [{"type": "text", "text": text}]}
    raise RpcError(-32601, "Method not found")


class Handler(BaseHTTPRequestHandler):
    timeout = 10

    def reply(self, status, body=None):
        data = b"" if body is None else json.dumps(body, ensure_ascii=False).encode()
        self.send_response(status)
        if body is not None:
            self.send_header("Content-Type", "application/json")
        if status == 405:
            self.send_header("Allow", "POST")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def error(self, status, code, message, request_id=None):
        self.reply(status, {"jsonrpc": "2.0", "id": request_id,
                            "error": {"code": code, "message": message}})

    def do_GET(self):
        self.reply(405)

    do_DELETE = do_GET

    def do_POST(self):
        # The MCP spec requires Origin validation against DNS rebinding
        origin = self.headers.get("Origin")
        if origin and origin not in ORIGINS:
            return self.reply(403)
        version = self.headers.get("MCP-Protocol-Version")
        if version and version not in VERSIONS:
            return self.error(400, -32600, "Unsupported protocol version")
        try:
            length = int(self.headers.get("Content-Length", ""))
        except ValueError:
            return self.reply(411)
        if not 0 < length <= MAX_BODY:
            return self.reply(413)
        try:
            message = json.loads(self.rfile.read(length))
        except (ValueError, RecursionError):
            return self.error(400, -32700, "Parse error")
        if not isinstance(message, dict):
            return self.error(400, -32600, "Invalid request")
        if "id" not in message or "method" not in message:
            return self.reply(202)
        params = message.get("params", {})
        if not isinstance(message["method"], str) or not isinstance(params, dict):
            return self.error(400, -32600, "Invalid request", message["id"])
        portuguese = self.headers.get("Host", "").endswith(".br")
        try:
            result = handle(message["method"], params, portuguese)
        except RpcError as exc:
            return self.error(200, exc.code, str(exc), message["id"])
        self.reply(200, {"jsonrpc": "2.0", "id": message["id"], "result": result})


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8765), Handler).serve_forever()
