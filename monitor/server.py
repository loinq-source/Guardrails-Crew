"""Máy chủ HTTP cục bộ: giao diện web, luồng sự kiện (SSE) và cổng MCP cho các thành viên."""
from __future__ import annotations

import hmac
import json
import mimetypes
import socketserver
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from . import ready
from .team import Team

WEB = Path(__file__).resolve().parent


def make_handler(team: Team, port: int):
    hosts = {f"localhost:{port}", f"127.0.0.1:{port}"}

    class H(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *a):  # noqa: D401
            pass

        def _host_ok(self) -> bool:
            # Chặn DNS rebinding: chỉ nhận khi Host là địa chỉ cục bộ của chính mình.
            return self.headers.get("Host", "") in hosts

        def _send(self, code: int, body: bytes, ctype: str = "application/json") -> None:
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def _json(self, obj, code: int = 200) -> None:
            self._send(code, json.dumps(obj, ensure_ascii=False).encode())

        def do_GET(self) -> None:  # noqa: N802
            if not self._host_ok():
                return self._send(403, b"host")
            u = urlparse(self.path)
            if u.path == "/api/state":
                return self._json(team.hub.snapshot())
            if u.path == "/api/check":
                return self._json(ready.run(team.project))
            if u.path == "/api/settings":
                return self._json({"members": team.team_settings(), "grants": team.grant_list(), "locked": any(m.proc for m in team.members.values()),
                                   "config": team.hub.config})
            if u.path == "/api/history":
                return self._json(team.hub.events)
            if u.path == "/api/events":
                return self._sse(int(parse_qs(u.query).get("since", ["0"])[0]))
            f = WEB / "index.html"  # monitor/ chứa cả mã Python: chỉ phát đúng trang giao diện
            if u.path not in ("/", "", "/index.html") or not f.is_file():
                return self._send(404, b"not found", "text/plain")
            self._send(200, f.read_bytes(), mimetypes.guess_type(f.name)[0] or "application/octet-stream")

        def _sse(self, since: int) -> None:
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            try:
                while True:
                    evs = team.hub.wait_events(since)
                    for e in evs:
                        self.wfile.write(f"data: {json.dumps(e, ensure_ascii=False)}\n\n".encode())
                    since += len(evs)
                    if not evs:
                        self.wfile.write(b": ping\n\n")
                    self.wfile.flush()
            except (BrokenPipeError, ConnectionResetError, OSError):
                pass

        def do_POST(self) -> None:  # noqa: N802
            if not self._host_ok():
                return self._send(403, b"host")
            try:
                body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
            except ValueError:
                return self._json({"error": "json"}, 400)
            path = urlparse(self.path).path
            if path == "/api/mcp":
                if not hmac.compare_digest(self.headers.get("X-Crew-Token", ""), team.token):
                    return self._json({"error": "token"}, 403)
                return self._json({"text": team.tool(body.get("role", ""), body.get("tool", ""), body.get("args") or {})})
            if self.headers.get("X-Crew") != "1":  # trình duyệt khác nguồn không đặt được header tuỳ biến
                return self._json({"error": "forbidden"}, 403)
            if path == "/api/setup":
                try:
                    team.configure(str(body.get("lang", "")), str(body.get("manager", "")))
                except ValueError as exc:
                    return self._json({"error": str(exc)}, 409)
                return self._json({"ok": True})
            if path == "/api/settings":
                try:
                    if isinstance(body.get("revoke"), dict):
                        team.revoke(str(body["revoke"].get("role", "")), str(body["revoke"].get("glob", "")))
                    else:
                        team.change_settings(body)
                except ValueError as exc:
                    return self._json({"error": str(exc)}, 400)
                return self._json({"ok": True})
            if path == "/api/say" and str(body.get("text", "")).strip():
                team.say(str(body["text"]).strip(), now=body.get("now") is True)
                return self._json({"ok": True})
            if path == "/api/access":
                try:
                    rid = int(body.get("id"))
                except (TypeError, ValueError):
                    return self._json({"error": "id không hợp lệ"}, 400)
                out = team.decide(rid, body.get("approve") is True, "human", str(body.get("reason", "")))
                return self._json({"ok": True, "text": out})
            if path == "/api/release":
                team.release_now()
                return self._json({"ok": True})
            return self._json({"error": "not found"}, 404)

    return H


class Server(ThreadingHTTPServer):
    daemon_threads = True

    def server_bind(self) -> None:
        # HTTPServer.server_bind gọi getfqdn(), có thể treo hàng chục giây khi DNS chậm; ta chỉ nghe ở localhost.
        socketserver.TCPServer.server_bind(self)
        self.server_name, self.server_port = "localhost", self.server_address[1]


def serve(team: Team, port: int) -> ThreadingHTTPServer:
    return Server(("127.0.0.1", port), make_handler(team, port))
