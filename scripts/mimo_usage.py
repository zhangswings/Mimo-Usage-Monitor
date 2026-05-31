#!/usr/bin/env python3
"""Xiaomi MIMO Token Usage Checker

Usage:
    ./mimo_usage.py [--threshold N] [--json]
"""

import json
import sys
import urllib.request
import urllib.error
from pathlib import Path
from argparse import ArgumentParser

API_URL = "https://platform.xiaomimimo.com/api/v1/tokenPlan/usage"
SCRIPT_DIR = Path(__file__).parent
COOKIE_FILE = SCRIPT_DIR.parent / ".mimo_cookies"

# ANSI colors
GREEN = "\033[32m"
YELLOW = "\033[33m"
RED = "\033[31m"
RST = "\033[0m"


def load_cookies(path: Path) -> str:
    if not path.exists():
        template = (
            "# 请将此行替换为你的浏览器 Cookie（从 platform.xiaomimimo.com 获取）\n"
            "# 格式: serviceToken=xxx; userId=xxx; api-platform_serviceToken=xxx; ...\n"
        )
        path.write_text(template)
        print(f"Cookie file not found, created template: {path}")
        print("Please edit this file and paste your browser cookies (single line, semicolon-separated).")
        print("Steps:")
        print("  1. Open https://platform.xiaomimimo.com in your browser")
        print("  2. Log in to your account")
        print("  3. Open DevTools (F12) → Application → Cookies")
        print("  4. Copy all cookies and paste into the file above")
        sys.exit(1)
    content = path.read_text().strip()
    if content.startswith("#"):
        print(f"Cookie file is still a template: {path}")
        print("Please edit this file and paste your browser cookies.")
        sys.exit(1)
    return content


def fetch_usage(cookies: str) -> dict:
    req = urllib.request.Request(
        API_URL,
        headers={
            "accept": "*/*",
            "accept-language": "zh",
            "content-type": "application/json",
            "cookie": cookies,
            "referer": "https://platform.xiaomimimo.com/console/plan-manage",
            "user-agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                          "AppleWebKit/537.36 (KHTML, like Gecko) "
                          "Chrome/147.0.0.0 Safari/537.36",
            "x-timezone": "Asia/Shanghai",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        print(f"Error: HTTP {e.code}. Your cookies may have expired.")
        sys.exit(1)
    except urllib.error.URLError as e:
        print(f"Error: {e.reason}. Check network connectivity.")
        sys.exit(1)


def fmt_tokens(n: int) -> str:
    if n >= 1_000_000_000:
        return f"{n / 1_000_000_000:.2f}B"
    if n >= 1_000_000:
        return f"{n / 1_000_000:.2f}M"
    if n >= 1_000:
        return f"{n / 1_000:.2f}K"
    return str(n)


def color_for(pct: float, threshold: int) -> str:
    if pct * 100 >= threshold:
        return RED
    if pct * 100 >= threshold - 20:
        return YELLOW
    return GREEN


def progress_bar(pct: float, width: int = 20) -> str:
    filled = int(pct * 100 / (100 / width))
    empty = width - filled
    return "█" * filled + "░" * empty


def main():
    parser = ArgumentParser(description="Xiaomi MIMO Token Usage Checker")
    parser.add_argument("--threshold", type=int, default=80, help="Alert threshold percent (default: 80)")
    parser.add_argument("--json", action="store_true", help="Output raw JSON only")
    args = parser.parse_args()

    cookies = load_cookies(COOKIE_FILE)
    data = fetch_usage(cookies)

    if data.get("code") != 0:
        msg = data.get("message", "unknown error")
        print(f"Error: API code {data.get('code')} — {msg}")
        print(f"Update cookies in: {COOKIE_FILE}")
        sys.exit(1)

    if args.json:
        print(json.dumps(data, indent=2, ensure_ascii=False))
        sys.exit(0)

    usage = data["data"]
    month = usage["monthUsage"]
    plan = usage["usage"]

    month_pct = month["percent"]
    month_item = month["items"][0]
    plan_pct = plan["percent"]
    plan_item = next(i for i in plan["items"] if i["name"] == "plan_total_token")

    c_month = color_for(month_pct, args.threshold)
    c_plan = color_for(plan_pct, args.threshold)

    print()
    print("  Xiaomi MIMO Token Usage")
    print("  ───────────────────────────────────────")
    print(f"  Monthly:  {c_month}{month_pct * 100:5.1f}%{RST}  "
          f"{progress_bar(month_pct)}  {fmt_tokens(month_item['used'])} / {fmt_tokens(month_item['limit'])}")
    print(f"  Plan:     {c_plan}{plan_pct * 100:5.1f}%{RST}  "
          f"{progress_bar(plan_pct)}  {fmt_tokens(plan_item['used'])} / {fmt_tokens(plan_item['limit'])}")
    print()

    if month_pct * 100 >= args.threshold:
        print(f"  {RED}⚠  Monthly usage exceeds {args.threshold}%!{RST}")
        sys.exit(2)


if __name__ == "__main__":
    main()
