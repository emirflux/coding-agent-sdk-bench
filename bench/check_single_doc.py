#!/usr/bin/env python3
"""Zero-dependency single-URL deterministic HTTP agent-readability checker.

Measures HTTP accessibility & readability signals (not live coding-agent task execution).
Excludes HTTP 405 Method Not Allowed on GET to MCP endpoints inside /llms.txt (0 penalty).
"""
from __future__ import annotations

import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser


UA = "OrnitoBot/1.0 (+https://ornitorank.me/bot)"
MAX_LLMS_LINKS = 8


class VisibleTextParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self._skip = 0
        self.words = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in ("script", "style", "noscript", "svg"):
            self._skip += 1

    def handle_endtag(self, tag: str) -> None:
        if tag in ("script", "style", "noscript", "svg") and self._skip > 0:
            self._skip -= 1

    def handle_data(self, data: str) -> None:
        if self._skip == 0:
            self.words += len(re.findall(r"\b\w+\b", data))


def fetch(url: str, accept: str = "text/html,application/xhtml+xml", timeout: int = 12) -> tuple[int, str, str, dict[str, str]]:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": accept})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read(512_000).decode("utf-8", errors="replace")
            hdrs = {k.lower(): v for k, v in resp.headers.items()}
            return resp.status, resp.geturl(), body, hdrs
    except urllib.error.HTTPError as e:
        body = e.read(64_000).decode("utf-8", errors="replace")
        hdrs = {k.lower(): v for k, v in e.headers.items()} if e.headers else {}
        return e.code, e.geturl() or url, body, hdrs
    except Exception as exc:
        return 0, url, str(exc), {}


def check_url(target_url: str) -> dict[str, object]:
    if not target_url.startswith(("http://", "https://")):
        target_url = "https://" + target_url

    parsed = urllib.parse.urlparse(target_url)
    origin = f"{parsed.scheme}://{parsed.netloc}"

    status, final_url, html_body, _ = fetch(target_url, accept="text/html,application/xhtml+xml")
    if status == 0:
        return {"url": target_url, "status": "network_error", "http_status": 0, "score": 0, "detail": html_body[:200]}
    if status in (403, 429, 503) and re.search(r"just a moment|cf-challenge|access denied|attention required", html_body, re.I):
        return {"url": target_url, "status": "waf_blocked", "http_status": status, "score": 0, "waf_blocked": True}

    parser = VisibleTextParser()
    parser.feed(html_body)
    visible_words = parser.words
    js_shell = visible_words < 40

    md_status, _, md_body, md_hdrs = fetch(target_url, accept="text/markdown")
    md_ct = md_hdrs.get("content-type", "").lower()
    supports_markdown = md_status == 200 and ("text/markdown" in md_ct or "text/plain" in md_ct and md_body.lstrip().startswith("#"))

    llms_url = f"{origin}/llms.txt"
    llms_status, _, llms_body, _ = fetch(llms_url, accept="text/plain,text/markdown,*/*")
    llms_found = llms_status == 200 and len(llms_body.strip()) > 20
    dead_links: list[str] = []
    excluded_405: list[str] = []

    if llms_found:
        raw_links = re.findall(r"https?://[^\s\)\]>\"']+", llms_body)
        unique_links = list(dict.fromkeys(raw_links))[:MAX_LLMS_LINKS]
        for link in unique_links:
            ls, _, _, _ = fetch(link, accept="*/*", timeout=8)
            if ls == 405:
                excluded_405.append(link)
            elif ls == 0 or ls >= 400:
                dead_links.append(f"{ls}:{link}")

    # Deterministic heuristic score (aligned with METHODOLOGY.md)
    score = 100
    findings: list[str] = []
    if js_shell:
        score -= 22
        findings.append("JS_SHELL_RISK")
    if not supports_markdown:
        score -= 10
        findings.append("NO_MARKDOWN_NEGOTIATION")
    if not llms_found:
        score -= 8
        findings.append("LLMS_TXT_MISSING")
    elif dead_links:
        penalty = min(20, 6 * len(dead_links))
        score -= penalty
        findings.append(f"LLMS_DEAD_LINKS({len(dead_links)})")
    score = max(0, score)

    return {
        "url": target_url,
        "final_url": final_url,
        "status": "ok",
        "http_status": status,
        "score": score,
        "supports_markdown": supports_markdown,
        "visible_words_nojs": visible_words,
        "js_shell_risk": js_shell,
        "llms_txt_found": llms_found,
        "llms_dead_links": dead_links,
        "llms_excluded_405": excluded_405,
        "waf_blocked": False,
        "findings": findings,
    }


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: check_single_doc.py <url> [min_score] [fail_on_waf] [fail_on_js_shell]", file=sys.stderr)
        return 2

    url = sys.argv[1]
    min_score = int(sys.argv[2]) if len(sys.argv) > 2 else 80
    fail_on_waf = (sys.argv[3].lower() == "true") if len(sys.argv) > 3 else True
    fail_on_js_shell = (sys.argv[4].lower() == "true") if len(sys.argv) > 4 else True

    res = check_url(url)
    print(json.dumps(res, indent=2))

    summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary_path:
        md = (
            f"### Coding-Agent Docs Readability Scorecard\n\n"
            f"| Metric | Result |\n| :--- | :--- |\n"
            f"| URL | `{res['url']}` |\n"
            f"| HTTP Status | `{res.get('http_status')}` ({res.get('status')}) |\n"
            f"| Heuristic Score | **`{res.get('score')}/100`** (min `{min_score}`) |\n"
            f"| `Accept: text/markdown` | `{res.get('supports_markdown', False)}` |\n"
            f"| `/llms.txt` Found | `{res.get('llms_txt_found', False)}` |\n"
            f"| Non-405 `/llms.txt` Errors | `{len(res.get('llms_dead_links', []))}` |\n"
            f"| Excluded `HTTP 405` (POST-only MCP) | `{len(res.get('llms_excluded_405', []))}` |\n"
            f"| Visible Words (No-JS) | `{res.get('visible_words_nojs', 'N/A')}` |\n\n"
            f"> Deterministic HTTP agent-readability signals (not live Claude Code/Cursor task execution). Powered by [coding-agent-sdk-bench](https://github.com/emirflux/coding-agent-sdk-bench).\n"
        )
        with open(summary_path, "a", encoding="utf-8") as f:
            f.write(md)

    if res.get("waf_blocked") and fail_on_waf:
        return 1
    if res.get("js_shell_risk") and fail_on_js_shell:
        return 1
    if int(res.get("score", 0)) < min_score:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
