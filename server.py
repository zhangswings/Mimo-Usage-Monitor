#!/usr/bin/env python3
"""MIMO Usage Dashboard Server"""

import json
import urllib.request
import urllib.error
from http.server import HTTPServer, SimpleHTTPRequestHandler
from pathlib import Path

PORT = 8787
SCRIPT_DIR = Path(__file__).parent
COOKIE_FILE = SCRIPT_DIR / ".mimo_cookies"

USAGE_URL = "https://platform.xiaomimimo.com/api/v1/tokenPlan/usage"
LIST_URL = "https://platform.xiaomimimo.com/api/v1/usage/token-plan/list?api-platform_ph=SGGrtha9y8EIOjSa1pOEQg%3D%3D"

COMMON_HEADERS = {
    "accept": "*/*",
    "accept-language": "zh",
    "content-type": "application/json",
    "origin": "https://platform.xiaomimimo.com",
    "referer": "https://platform.xiaomimimo.com/console/plan-manage?userId=87122338",
    "user-agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/147.0.0.0 Safari/537.36",
    "x-timezone": "Asia/Shanghai",
}


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(SCRIPT_DIR), **kwargs)

    def do_GET(self):
        if self.path == "/" or self.path == "/index.html":
            self.path = "/index.html"
            return super().do_GET()
        if self.path == "/api/usage":
            return self._proxy_get(USAGE_URL)
        return super().do_GET()

    def do_POST(self):
        if self.path == "/api/usage/list":
            return self._proxy_post(LIST_URL)
        self.send_error(404)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def _load_cookies(self):
        try:
            content = COOKIE_FILE.read_text().strip()
            if content.startswith("#"):
                return None
            return content
        except FileNotFoundError:
            template = (
                "# 请将此行替换为你的浏览器 Cookie（从 platform.xiaomimimo.com 获取）\n"
                "# 格式: serviceToken=xxx; userId=xxx; api-platform_serviceToken=xxx; ...\n"
            )
            COOKIE_FILE.write_text(template)
            return None

    def _proxy_get(self, url):
        cookies = self._load_cookies()
        if not cookies:
            return self._json_error("Cookie file not found", 500)
        headers = {**COMMON_HEADERS, "cookie": cookies}
        req = urllib.request.Request(url, headers=headers)
        return self._do_proxy(req)

    def _proxy_post(self, url):
        cookies = self._load_cookies()
        if not cookies:
            return self._json_error("Cookie file not found", 500)
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length) if length else b"{}"
        headers = {**COMMON_HEADERS, "cookie": cookies}
        req = urllib.request.Request(url, data=body, headers=headers, method="POST")
        return self._do_proxy(req)

    def _do_proxy(self, req):
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read())
        except urllib.error.HTTPError as e:
            return self._json_error(f"Upstream HTTP {e.code}", e.code)
        except urllib.error.URLError as e:
            return self._json_error(f"Network error: {e.reason}", 502)
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode())

    def _json_error(self, msg, code):
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps({"error": msg}).encode())

    def log_message(self, fmt, *args):
        print(f"[MIMO] {args[0]}")


def main():
    server = HTTPServer(("127.0.0.1", PORT), Handler)
    print(f"MIMO Usage Dashboard running at http://localhost:{PORT}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down.")
        server.server_close()


if __name__ == "__main__":
    main()
