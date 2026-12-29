"""Run the normal API against a private, in-memory worker workspace.

The browser supplies a method, an /api/ path and a base64 request body. No
sockets are opened. The same handler validates input and formats downloads.
The worker sets the package name at startup. A bundled demo/adapter.py may
supply make_store(root), configure(app), or handle(method, path, params, body).
A handle hook returns (status, mime, bytes) or None for normal routing.
"""
import base64
from email.message import Message
from importlib import import_module
from io import BytesIO
import json
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory
from threading import BoundedSemaphore
from types import SimpleNamespace
from urllib.parse import parse_qsl, urlsplit


PACKAGE = "talent"
REQUIRE_ADAPTER = False


def initialize(package):
    """Initialize once in this worker, after unpacking the app in its cwd."""
    global _request, _adapter

    if package != PACKAGE:
        raise ValueError("Unexpected demo package")
    module = import_module(package + ".server")
    adapter = Path("demo/adapter.py")
    hooks = run_path(str(adapter)) if REQUIRE_ADAPTER else {}
    _adapter = hooks.get("handle")
    workspace = TemporaryDirectory(prefix="demo-")
    factory = hooks.get("make_store") or module.Store
    app = SimpleNamespace(
        workspace=workspace,
        store=factory(Path(workspace.name)),
        server_port=0,
        preview_lock=BoundedSemaphore(1),
        request_header="X-" + package,
    )
    if "configure" in hooks:
        hooks["configure"](app)

    class WorkerRequest(module.Handler):
        def __init__(self, method, url, body):
            self.server = app
            self.command = method
            self.path = url
            self.headers = Message()
            # Model a same-origin JSON request in memory, with no web listener.
            self.headers["Host"] = "localhost:0"
            self.headers[app.request_header] = "1"
            self.headers["Content-Type"] = "application/json"
            self.headers["Content-Length"] = str(len(body))
            if hasattr(app, "session_cookie"):
                self.headers["Cookie"] = app.session_cookie
            self.rfile = BytesIO(body)
            self.wfile = BytesIO()
            self.response = Message()

        def send_response(self, code, message=None):
            self.status = code

        def send_header(self, name, value):
            self.response[name] = value

        def end_headers(self):
            pass

    _request = WorkerRequest


def _response(status, mime, body, filename=None):
    reply = {"status": status, "mime": mime, "body": base64.b64encode(body).decode("ascii")}
    if filename:
        reply["filename"] = filename
    return json.dumps(reply, separators=(",", ":"))


def dispatch(method, url, body64=""):
    """Return the API response as a JSON string, including binary downloads."""
    try:
        parsed = urlsplit(url)
        body = base64.b64decode(body64, validate=True)
    except (TypeError, ValueError):
        return _response(400, "application/json", b'{"error":"Invalid request"}')
    if (method not in ("GET", "POST") or parsed.scheme or parsed.netloc
            or not parsed.path.startswith("/api/")):
        return _response(404, "application/json", b'{"error":"Unknown demo route"}')

    if _adapter:
        params = dict(parse_qsl(parsed.query, keep_blank_values=True))
        response = _adapter(method, parsed.path, params, body)
        if response is not None:
            return _response(*response)

    request = _request(method, url, body)
    if method == "GET":
        request.do_GET()
    else:
        request.do_POST()
    return _response(
        request.status,
        request.response["Content-Type"],
        request.wfile.getvalue(),
        request.response.get_filename(),
    )
