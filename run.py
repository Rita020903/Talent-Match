"""Run the local Talent Match server with the Python standard library."""

import argparse
from pathlib import Path
import sys


def main():
    if sys.version_info < (3, 10):
        sys.exit("Python 3.10 or newer is required.")
    parser = argparse.ArgumentParser(description="Talent Match · job evidence review")
    parser.add_argument("--port", type=int, default=8781, help="Loopback port (default 8781)")
    parser.add_argument(
        "--data",
        type=Path,
        default=Path(__file__).resolve().parent / ".talent",
        help="Folder for talent.sqlite3 (default .talent next to run.py)",
    )
    parser.add_argument(
        "--empty", action="store_true", help="Skip loading examples. Existing records are kept."
    )
    parser.add_argument("--model", help="Name of an optional local chat model")
    parser.add_argument("--model-port", default=11434, type=int, help="Local chat completions port")
    opts = parser.parse_args()
    if not 1 <= opts.model_port <= 65535:
        parser.error("Invalid model port.")
    model = (
        (f"http://127.0.0.1:{opts.model_port}/v1/chat/completions", opts.model)
        if opts.model
        else None
    )
    if not 0 <= opts.port <= 65535:
        parser.error("Port must be between 0 and 65535.")
    try:
        import sqlite3
    except ImportError:
        sys.exit("SQLite support is required. Install Python with the sqlite3 module.")
    from talent.server import Server

    try:
        server = Server(opts.port, opts.data, empty=opts.empty, model=model)
    except (OSError, sqlite3.Error) as exc:
        sys.exit(f"Unable to start ({exc}). Try --port 8782 or --data <writable folder>.")
    with server:
        print(
            f"Talent Match · http://127.0.0.1:{server.server_port}/  ·  Ctrl+C to stop",
            flush=True,
        )
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
