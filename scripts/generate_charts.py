"""Generate 4 publication-grade dark & light SVG charts for coding-agent-sdk-bench."""
from __future__ import annotations

import json
import xml.sax.saxutils as saxutils
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
ASSETS_DIR = ROOT / "assets"

THEMES: dict[str, dict[str, str]] = {
    "light": {
        "bg": "#ffffff", "card": "#f8fafc", "border": "#e2e8f0",
        "title": "#0f172a", "text": "#334155", "muted": "#64748b",
        "accent": "#6d38f5", "green": "#059669", "amber": "#d97706", "red": "#dc2626", "bar_bg": "#e2e8f0",
    },
    "dark": {
        "bg": "#0b1120", "card": "#111827", "border": "#1e293b",
        "title": "#f8fafc", "text": "#cbd5e1", "muted": "#94a3b8",
        "accent": "#a78bfa", "green": "#34d399", "amber": "#fbbf24", "red": "#f87171", "bar_bg": "#1e293b",
    },
}


def _esc(val: Any) -> str:
    return saxutils.escape(str(val))


def _svg_wrap(w: int, h: int, body: str, t: dict[str, str]) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">\n'
        f'  <rect width="{w}" height="{h}" rx="14" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1"/>\n'
        f'  <g font-family="-apple-system, BlinkMacSystemFont, Segoe UI, Inter, Roboto, sans-serif">\n'
        f'{body}\n'
        f'  </g>\n'
        f'</svg>\n'
    )


def render_category_chart(data: dict[str, Any], theme_name: str) -> str:
    t = THEMES[theme_name]
    cats = data["categories"]
    s = data["summary"]
    w = 960
    h = 430
    parts = [
        f'    <text x="32" y="42" font-size="22" font-weight="700" fill="{t["title"]}">Coding-Agent SDK Docs Readiness by Category (Dec 2026)</text>',
        f'    <text x="32" y="66" font-size="13" fill="{t["muted"]}">Live OrnitoBot/1.0 audit of {s["total_sdks"]} API/SDK docs — agent-readability HTTP signals (not live agent task evals)</text>',
    ]
    kpis = [
        ("Reachable Docs", f"{s['reachable']} / {s['total_sdks']}", t["accent"]),
        ("Accept: text/markdown", f"{s['supports_markdown_count']} / {s['reachable']}", t["green"]),
        ("/llms.txt Published", f"{s['llms_txt_count']} / {s['reachable']}", t["amber"]),
        ("WAF 403 / JS-Shell", f"{s['waf_blocked']} WAF · {s['js_shell_sites']} JS", t["red"]),
    ]
    cw = 212
    for i, (lbl, val, col) in enumerate(kpis):
        cx = 32 + i * (cw + 16)
        parts.append(f'    <rect x="{cx}" y="86" width="{cw}" height="62" rx="10" fill="{t["card"]}" stroke="{t["border"]}"/>')
        parts.append(f'    <text x="{cx + 14}" y="108" font-size="11" fill="{t["muted"]}">{_esc(lbl)}</text>')
        parts.append(f'    <text x="{cx + 14}" y="134" font-size="19" font-weight="800" fill="{col}">{_esc(val)}</text>')

    bar_x = 240
    bar_w = 500
    for i, c in enumerate(cats):
        y = 180 + i * 42
        sc = float(c["mean_dx_score"])
        bw = int((sc / 100.0) * bar_w)
        col = t["green"] if sc >= 85 else (t["amber"] if sc >= 70 else t["red"])
        parts.append(f'    <text x="{bar_x - 14}" y="{y + 18}" font-size="13" font-weight="600" text-anchor="end" fill="{t["text"]}">{_esc(c["category"])}</text>')
        parts.append(f'    <rect x="{bar_x}" y="{y + 4}" width="{bar_w}" height="20" rx="5" fill="{t["bar_bg"]}"/>')
        parts.append(f'    <rect x="{bar_x}" y="{y + 4}" width="{bw}" height="20" rx="5" fill="{col}"/>')
        parts.append(f'    <text x="{bar_x + bar_w + 14}" y="{y + 19}" font-size="13" font-weight="700" fill="{col}">{sc:.1f}</text>')
        parts.append(f'    <text x="{bar_x + bar_w + 62}" y="{y + 19}" font-size="11" fill="{t["muted"]}">MD {c["markdown_pct"]:.0f}% · llms {c["llms_txt_pct"]:.0f}%</text>')

    parts.append(f'    <text x="32" y="{h - 18}" font-size="11" fill="{t["muted"]}">Reproduce: python bench/run_sdk_docs_bench.py · Live re-test: ornitorank.me/tools/agent-docs-qa</text>')
    return _svg_wrap(w, h, "\n".join(parts), t)


def render_leaderboard_chart(data: dict[str, Any], theme_name: str) -> str:
    t = THEMES[theme_name]
    ok = sorted(
        [x for x in data["sdks"] if x["status"] == "ok" and x["agent_dx_score"] is not None],
        key=lambda x: (x["agent_dx_score"], x["name"]),
    )
    # Show 12 lowest reachable + 10 top leaders = 22 high-contrast rows
    lowest = ok[:12]
    highest = ok[-10:] if len(ok) > 12 else []
    seen = set()
    picked = []
    for item in lowest + highest:
        if item["name"] not in seen:
            seen.add(item["name"])
            picked.append(item)
    picked.sort(key=lambda x: (x["agent_dx_score"], x["name"]))

    w = 960
    row_h = 26
    top_y = 100
    h = top_y + len(picked) * row_h + 56
    bar_x = 245
    bar_w = 470
    parts = [
        f'    <text x="32" y="42" font-size="22" font-weight="700" fill="{t["title"]}">API/SDK Agent DX Score: Lowest Gaps vs. Leaders (Dec 2026)</text>',
        f'    <text x="32" y="65" font-size="13" fill="{t["muted"]}">Showing bottom 12 vs. top 10 reachable docs (full 50-SDK CSV in data/sdk-bench-50.csv)</text>',
    ]
    for i, b in enumerate(picked):
        y = top_y + i * row_h
        sc = int(b["agent_dx_score"])
        bw = int((sc / 100.0) * bar_w)
        col = t["green"] if sc >= 90 else (t["amber"] if sc >= 75 else t["red"])
        lbl = f'{b["name"]} ({b["category"].split(" ")[0]})'
        parts.append(f'    <text x="{bar_x - 12}" y="{y + 16}" font-size="11.5" text-anchor="end" fill="{t["text"]}">{_esc(lbl)}</text>')
        parts.append(f'    <rect x="{bar_x}" y="{y + 4}" width="{bar_w}" height="15" rx="4" fill="{t["bar_bg"]}"/>')
        parts.append(f'    <rect x="{bar_x}" y="{y + 4}" width="{bw}" height="15" rx="4" fill="{col}"/>')
        tag_parts = []
        if b["supports_markdown"]:
            tag_parts.append(f'MD -{b["token_savings_pct"]:.0f}%')
        if b["llms_dead_links"] > 0:
            tag_parts.append(f'{b["llms_dead_links"]} dead')
        elif not b["llms_txt_found"]:
            tag_parts.append("no llms.txt")
        if b["js_shell_risk"]:
            tag_parts.append("JS-shell")
        tag = " · ".join(tag_parts) if tag_parts else "Ready"
        parts.append(f'    <text x="{bar_x + bar_w + 12}" y="{y + 16}" font-size="11.5" font-weight="700" fill="{col}">{sc}</text>')
        parts.append(f'    <text x="{bar_x + bar_w + 46}" y="{y + 16}" font-size="10.5" fill="{t["muted"]}">{_esc(tag)}</text>')

    parts.append(f'    <text x="32" y="{h - 18}" font-size="11" fill="{t["muted"]}">Powered by OrnitoRank (ornitorank.me/tools/agent-docs-qa) · github.com/emirflux/coding-agent-sdk-bench</text>')
    return _svg_wrap(w, h, "\n".join(parts), t)


def main() -> int:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    data = json.loads((DATA_DIR / "sdk-bench-50.json").read_text(encoding="utf-8"))
    for theme in ("light", "dark"):
        (ASSETS_DIR / f"sdk-category-readiness-{theme}.svg").write_text(
            render_category_chart(data, theme), encoding="utf-8"
        )
        (ASSETS_DIR / f"sdk-leaderboard-gaps-{theme}.svg").write_text(
            render_leaderboard_chart(data, theme), encoding="utf-8"
        )
    print(f"Generated 4 SVG charts in {ASSETS_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
