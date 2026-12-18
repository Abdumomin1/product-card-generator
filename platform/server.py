"""Local HTTP server for the Maff Product Card Generator platform.

Serves static files from the repository root and exposes JSON endpoints:
  GET  /api/health
  POST /api/lookup
  GET  /api/verified
  POST /api/verified
  DELETE /api/verified?key=...
"""
from __future__ import annotations

import argparse
import http.server
import json
import mimetypes
import os
import sys
import urllib.parse
import webbrowser
from pathlib import Path
from typing import Any

PLATFORM_DIR = Path(__file__).resolve().parent
ROOT = PLATFORM_DIR.parent
if str(PLATFORM_DIR) not in sys.path:
    sys.path.insert(0, str(PLATFORM_DIR))

import verifier  # noqa: E402

mimetypes.add_type("font/woff2", ".woff2")
mimetypes.add_type("application/json; charset=utf-8", ".json")
mimetypes.add_type("application/javascript; charset=utf-8", ".js")
mimetypes.add_type("text/markdown; charset=utf-8", ".md")


class PlatformHandler(http.server.SimpleHTTPRequestHandler):
    """Serves static assets and verification API."""

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def end_headers(self) -> None:
        path = urllib.parse.urlparse(self.path).path
        if path == "/" or path.endswith((".html", ".js", ".json", ".css")) or path.startswith("/api/"):
            self.send_header("Cache-Control", "no-store, no-cache, must-revalidate")
        super().end_headers()

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        sys.stderr.write(f"[platform] {self.address_string()} - {format % args}\n")

    def _send_json(self, code: int, payload: Any) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_json_body(self) -> dict[str, Any]:
        length = int(self.headers.get("Content-Length") or "0")
        if length <= 0 or length > 2_000_000:
            raise ValueError("Некорректный размер запроса.")
        raw = self.rfile.read(length)
        data = json.loads(raw.decode("utf-8"))
        if not isinstance(data, dict):
            raise ValueError("Ожидался JSON-объект.")
        return data

    def do_GET(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/api/health":
            self._send_json(
                200,
                {
                    "ok": True,
                    "mode": "platform",
                    "port": self.server.server_port,
                    "verifiedCount": len(verifier.load_verified()),
                    "collectionsCount": len(verifier.load_collections()),
                },
            )
            return
        if parsed.path == "/api/verified":
            self._send_json(200, {"ok": True, "items": verifier.load_verified()})
            return
        super().do_GET()

    def do_POST(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        try:
            body = self._read_json_body()
        except Exception as exc:
            self._send_json(400, {"ok": False, "error": str(exc)})
            return

        if parsed.path == "/api/lookup":
            query = str(body.get("query") or "").strip()
            if not query:
                self._send_json(400, {"ok": False, "error": "Введите название или артикул товара."})
                return
            result = verifier.lookup_product(
                query=query,
                factory=str(body.get("factory") or "").strip(),
                collection=str(body.get("collection") or "").strip(),
                article=str(body.get("article") or "").strip(),
                online=bool(body.get("online", True)),
                use_catalog_sheet=bool(body.get("useCatalogSheet", body.get("online", True))),
            )
            self._send_json(200, result)
            return

        if parsed.path == "/api/verified":
            try:
                saved = verifier.save_verified_entry(body)
            except ValueError as exc:
                self._send_json(400, {"ok": False, "error": str(exc)})
                return
            self._send_json(200, {"ok": True, "item": saved, "items": verifier.load_verified()})
            return

        self._send_json(404, {"ok": False, "error": "Неизвестный эндпоинт."})

    def do_DELETE(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/api/verified":
            qs = urllib.parse.parse_qs(parsed.query)
            key = (qs.get("key") or [""])[0]
            removed = verifier.delete_verified_entry(key)
            if not removed:
                self._send_json(404, {"ok": False, "error": "Запись не найдена."})
                return
            self._send_json(200, {"ok": True, "items": verifier.load_verified()})
            return
        self._send_json(404, {"ok": False, "error": "Неизвестный эндпоинт."})


def create_server(host: str = "127.0.0.1", port: int = 8090) -> http.server.ThreadingHTTPServer:
    http.server.ThreadingHTTPServer.allow_reuse_address = True
    return http.server.ThreadingHTTPServer((host, port), PlatformHandler)


def main() -> None:
    parser = argparse.ArgumentParser(description="Локальная платформа генератора карточек Maff")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=int(os.environ.get("PORT", "8090")))
    parser.add_argument("--open", action="store_true", help="Открыть платформу в браузере")
    args = parser.parse_args()

    srv = create_server(args.host, args.port)
    url = f"http://{args.host}:{srv.server_port}/"
    print(f"Платформа карточек Maff запущена: {url}")
    print("Нажмите Ctrl+C для остановки.")
    if args.open:
        webbrowser.open(url)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nОстановка платформы...")
    finally:
        srv.server_close()


if __name__ == "__main__":
    main()
