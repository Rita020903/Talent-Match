"""Small loopback HTTP API. Only the named assets below are public files."""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit

from . import engine
from .store import Conflict, Missing, Store, clean


def pack(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(",", ":"))


STATIC = Path(__file__).with_name("static")
ASSETS = {
    "/language.js": ("language.js", "text/javascript"),
    "/language.css": ("language.css", "text/css"),
    "/en.js": ("en.js", "text/javascript"),
    "/": ("index.html", "text/html"),
    "/index.html": ("index.html", "text/html"),
    "/style.css": ("style.css", "text/css"),
    "/app.js": ("app.js", "text/javascript"),
    "/actions.js": ("actions.js", "text/javascript"),
    "/icon.svg": ("icon.svg", "image/svg+xml"),
}

MAX_BODY = 4 * 1024 * 1024


def unique_fields(pairs):
    fields = {}
    for key, value in pairs:
        if key in fields:
            raise ValueError("参数名称重复。")
        fields[key] = value
    return fields


def reject_constant(_):
    raise ValueError("JSON 数值无效。")


def decode_payload(raw):
    try:
        payload = json.loads(
            raw.decode("utf-8"), object_pairs_hook=unique_fields, parse_constant=reject_constant
        )
        # Reject unpaired surrogate escapes and numbers that overflow to infinity.
        pack(payload).encode("utf-8")
    except (ValueError, RecursionError, OverflowError):
        raise ValueError("请提交格式正确的 UTF-8 JSON。") from None
    if not isinstance(payload, dict):
        raise ValueError("请提交 JSON 对象。")
    return payload


class Handler(BaseHTTPRequestHandler):
    def setup(self):
        super().setup()
        self.connection.settimeout(25)

    def log_message(self, *args):
        # A request URL can include a row ID or a search term.
        pass

    def reply(self, code, content, kind="application/json", download=None):
        body = content if isinstance(content, bytes) else pack(content).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; style-src 'self' 'unsafe-inline'; "
            "img-src 'self' data: blob:; object-src 'none'; frame-ancestors 'none'; "
            "base-uri 'none'; form-action 'self'",
        )
        if download:
            self.send_header("Content-Disposition", f'attachment; filename="talent-{download}.csv"')
        self.end_headers()
        self.wfile.write(body)

    def error(self, code, message):
        self.reply(code, {"error": message})

    def local_request(self):
        port = self.server.server_port
        hosts = self.headers.get_all("Host", [])
        if len(hosts) != 1 or hosts[0].lower() not in {f"127.0.0.1:{port}", f"localhost:{port}"}:
            return False
        # A README or portfolio may link to the static home page, never to data.
        if (
            self.command == "GET"
            and self.path in ("/", "/index.html")
            and self.headers.get("Sec-Fetch-Mode") == "navigate"
        ):
            return True
        origins = self.headers.get_all("Origin", [])
        return (not origins or origins == ["http://" + hosts[0].lower()]) and (
            self.headers.get("Sec-Fetch-Site") != "cross-site"
        )

    def get(self, path, query):
        if path in ASSETS:
            name, mime = ASSETS[path]
            return self.reply(200, (STATIC / name).read_bytes(), mime)
        store = self.server.store
        if path == "/api/view":
            return self.reply(200, store.view(query))
        if path == "/api/export":
            text = store.export(query)
            return self.reply(200, text.encode("utf-8-sig"), "text/csv", query["kind"])
        self.error(404, "没有这个入口。")

    def post(self, path):
        if path not in ("/api/extract", "/api/job", "/api/resume", "/api/generate", "/api/review"):
            return self.error(404, "没有这个入口。")
        if (
            self.headers.get_all("X-Talent") != ["1"]
            or self.headers.get_content_type() != "application/json"
        ):
            return self.error(403, "请从本机简历工作台提交。")
        lengths = self.headers.get_all("Content-Length", [])
        if (
            self.headers.get("Transfer-Encoding") is not None
            or len(lengths) != 1
            or not lengths[0].isascii()
            or not lengths[0].isdigit()
            or len(lengths[0]) > 10
        ):
            return self.error(400, "请求长度无效。")
        size = int(lengths[0])
        if not 0 < size <= MAX_BODY:
            return self.error(413, "请求体不能为空且不能超过 4 MiB。")
        raw = self.rfile.read(size)
        if len(raw) != size:
            return self.error(400, "请求体不完整。")
        data = decode_payload(raw)
        store = self.server.store
        if path == "/api/extract":
            source = clean(data.get("text"), "岗位说明", 12000)
            return self.reply(200, {"keys": engine.extract(source)})
        if path in ("/api/job", "/api/resume"):
            return self.reply(200, store.add(data, "jobs" if path == "/api/job" else "resumes"))
        return self.reply(
            200, store.review(data) if path == "/api/review" else store.generate(data)
        )

    def dispatch(self):
        if not self.local_request():
            return self.error(403, "请通过本机工作台访问。")
        try:
            parsed = urlsplit(self.path)
            if parsed.scheme or parsed.netloc:
                return self.error(400, "请求路径无效。")
            query = unique_fields(
                parse_qsl(parsed.query, keep_blank_values=True, errors="strict", max_num_fields=20)
            )
            if self.command == "GET":
                return self.get(parsed.path, query)
            return self.post(parsed.path)
        except Conflict as exc:
            self.error(409, str(exc)[:180])
        except Missing as exc:
            self.error(404, str(exc))
        except UnicodeError:
            self.error(400, "请检查文本编码。")
        except ValueError as exc:
            self.error(400, str(exc)[:180] or "请求参数无效。")
        except (ConnectionError, TimeoutError):
            raise
        except Exception as exc:
            print("Server error", type(exc).__name__, flush=True)
            self.error(500, "无法完成请求，请检查本机数据目录和服务状态。")

    def do_GET(self):
        try:
            self.dispatch()
        except (ConnectionError, TimeoutError):
            pass

    do_POST = do_GET


class Server(ThreadingHTTPServer):
    def __init__(self, port, directory, empty=False, model=None):
        # Reserve the port before initializing a workspace.
        super().__init__(("127.0.0.1", port), Handler)
        try:
            self.store = Store(directory, empty=empty, model=model)
        except BaseException:
            self.server_close()
            raise
