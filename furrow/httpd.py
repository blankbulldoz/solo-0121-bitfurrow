from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json, mimetypes
from .routes import Service
from .inputs import Rejection
from .raw import stream

ASSETS = Path(__file__).resolve().parent.parent / "public"


class Server(ThreadingHTTPServer):
    request_queue_size = 64

    def __init__(self, addr):
        self.service = Service()
        super().__init__(addr, Handler)


class Handler(BaseHTTPRequestHandler):
    timeout = 15

    def log_message(self, *args):
        pass

    def reply(self, status, data, kind="application/json"):
        if not isinstance(data, bytes):
            data = json.dumps(data, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path.startswith("/furrow/raw/"):
            return self.invoke("raw", self.path[12:])
        name = "index.html" if self.path == "/" else self.path[1:]
        if not name or "/" in name or not (ASSETS / name).is_file():
            return self.reply(404, {"error": "找不到资源"})
        self.reply(
            200,
            (ASSETS / name).read_bytes(),
            mimetypes.guess_type(name)[0] or "text/plain",
        )

    def do_POST(self):
        if not self.path.startswith("/furrow/"):
            return self.reply(404, {"error": "未知路径"})
        try:
            if self.headers.get_content_type() != "application/json":
                raise ValueError
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 262144:
                raise ValueError
            body = json.loads(self.rfile.read(length))
            if not isinstance(body, dict):
                raise ValueError
        except (ValueError, RecursionError):
            return self.reply(400, {"error": "请提交不超过 256 KiB 的 JSON 对象"})
        self.invoke(self.path[8:], body)

    def invoke(self, action, body):
        svc = self.server.service
        key = (
            svc.journal.begin(action)
            if action not in ("state", "journal", "memory")
            else None
        )
        status = 500
        result = {}
        try:
            if action == "raw" and self.command == "GET":
                result = stream(self, svc.catalog, body)
                status = 200
            else:
                result = svc.handle_action(action, body)
                status = 200
                self.reply(status, result)
        except Rejection as e:
            status = e.status
            self.reply(status, {"error": str(e)})
        except (ConnectionError, TimeoutError):
            status = 499
        except (OSError, MemoryError):
            status = 503
            self.reply(503, {"error": "系统资源暂不可用"})
        finally:
            if key:
                svc.journal.finish(key, status, result)
