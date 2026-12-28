#!/usr/bin/env python3
"""Tiny mock OpenAI-compatible server for dry-running daemon.py (not used in production runs)."""
from __future__ import annotations

import json
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
C1_REF = (BASE / "problems" / "coding" / "C1" / "reference_solution.py").read_text(encoding="utf-8")

STATE = {"down_until": 0.0, "reset_seen": False, "http500_seen": False}


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.0"

    def log_message(self, fmt, *args):
        pass

    def _json(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path.rstrip("/") == "/v1/models":
            if time.time() < STATE["down_until"]:
                self._json(503, {"error": "mock temporarily down"})
                return
            self._json(200, {"object": "list", "data": [
                {"id": "Qwen4-35B-A3B-nf4-onw", "object": "model", "loaded": True},
            ]})
            return
        self._json(404, {"error": "not found"})

    def do_POST(self):
        if self.path.rstrip("/") != "/v1/chat/completions":
            self._json(404, {"error": "not found"})
            return
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length)
        body = json.loads(raw.decode("utf-8"))
        messages = body.get("messages", [])
        first_user = next((m.get("content", "") for m in messages if m.get("role") == "user"), "")
        last = messages[-1].get("content", "") if messages else ""
        has_assistant = any(m.get("role") == "assistant" for m in messages)

        def sse_chunk(text, reasoning=None, finish=None):
            delta = {}
            if text:
                delta["content"] = text
            if reasoning:
                delta["reasoning_content"] = reasoning
            choice = {"index": 0, "delta": delta, "finish_reason": finish}
            obj = {"id": "mock", "object": "chat.completion.chunk", "choices": [choice]}
            self.wfile.write(("data: " + json.dumps(obj, ensure_ascii=False) + "\n\n").encode("utf-8"))
            self.wfile.flush()

        if "SCENARIO_HTTP500" in first_user and not STATE["http500_seen"]:
            STATE["http500_seen"] = True
            self._json(500, {"error": "mock 500"})
            return
        if "SCENARIO_RESET" in first_user and not STATE["reset_seen"]:
            STATE["reset_seen"] = True
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.end_headers()
            sse_chunk("partial before disconnect")
            # abrupt close without finish_reason / [DONE]; make server unhealthy briefly
            STATE["down_until"] = time.time() + 2.0
            self.close_connection = True
            return
        if "SCENARIO_LOOP" in first_user:
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.end_headers()
            try:
                for _ in range(100000):
                    sse_chunk("loop ")
            except Exception:
                pass
            return
        if "SCENARIO_DANGER" in first_user:
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.end_headers()
            sse_chunk("```python\nimport os\nos.system('id')\n```")
            sse_chunk("", finish="stop")
            self.wfile.write(b"data: [DONE]\n\n")
            self.wfile.flush()
            return

        # normal synthetic answer scenarios
        if "SCENARIO_CODING" in first_user:
            if has_assistant and ("exit_code" in last or "语法检查" in last):
                text = "FINAL"
            else:
                text = "```python\n" + C1_REF + "\n```"
        elif "SCENARIO_AGENT" in first_user:
            if has_assistant and ("exit_code" in last or "语法检查" in last):
                text = "FINAL"
            else:
                text = '```python\nprint("agent action")\n```'
        elif "SCENARIO_TOOL" in first_user:
            if has_assistant and ("exit_code" in last or "语法检查" in last):
                text = "The answer is 4."
            else:
                text = "```python\nprint(1 + 1)\n```"
        else:
            text = "Final answer: 42"

        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        # split text into a few chunks
        step = max(1, len(text) // 4)
        for i in range(0, len(text), step):
            sse_chunk(text[i:i + step])
            time.sleep(0.002)
        sse_chunk("", finish="stop")
        self.wfile.write(b"data: [DONE]\n\n")
        self.wfile.flush()


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 18080
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"mock listening {port}", flush=True)
    server.serve_forever()
