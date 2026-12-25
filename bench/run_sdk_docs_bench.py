"""Live Reproducible Coding-Agent SDK Documentation Benchmark (50 Global API/SDKs).

Measures deterministic agent-readability HTTP signals (NOT live Claude Code,
Cursor, or Codex task execution):
  1. HTTP Reachability & WAF 401/403/406/429 blocks
  2. Accept: text/markdown negotiation & estimated token savings %
  3. /llms.txt & /llms-full.txt presence + up to 8 sampled links checked for non-2xx
  4. robots.txt AI search & coding-agent user-fetcher rules (via ornito.audit.geo_readiness)
  5. No-JS visible word count & <pre> code block density (js_shell_risk)
  6. /.well-known/mcp.json & /openapi.json machine discovery

Zero fabricated scores. WAF blocks, raw HTTP evidence, and transport errors are reported honestly.
"""
from __future__ import annotations

import csv
import json
import re
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urljoin, urlparse

import httpx

from ornito.audit.geo_readiness import parse_robots_for_bots

ROOT = Path(__file__).resolve().parents[1]
TARGETS_PATH = ROOT / "scripts" / "sdk_targets.json"
DATA_DIR = ROOT / "data"

USER_AGENT = "OrnitoBot/1.0 (+https://ornitorank.me/bot)"
SEARCH_AND_USER_BOTS = ("OAI-SearchBot", "ChatGPT-User", "PerplexityBot", "Claude-SearchBot", "Claude-User")
TRAINING_BOTS = ("GPTBot", "ClaudeBot", "Google-Extended")
MAX_LLMS_LINKS = 8


def _strip_readable(html: str) -> str:
    txt = re.sub(r"<script[\s\S]*?</script>", " ", html, flags=re.I)
    txt = re.sub(r"<style[\s\S]*?</style>", " ", txt, flags=re.I)
    txt = re.sub(r"<svg[\s\S]*?</svg>", " ", txt, flags=re.I)
    txt = re.sub(r"<noscript[\s\S]*?</noscript>", " ", txt, flags=re.I)
    txt = re.sub(r"<[^>]+>", " ", txt)
    return re.sub(r"\s+", " ", txt).strip()


def _extract_llms_links(text: str, base_url: str) -> list[str]:
    found: list[str] = []
    seen: set[str] = set()
    for pat in (r"\]\((https?://[^\s)]+|/[^\s)]+)\)", r"(https?://[^\s)\]>'\"]+)"):
        for m in re.finditer(pat, text):
            u = m.group(1).strip().rstrip(".,;:")
            if u.startswith("/"):
                u = urljoin(base_url, u)
            if not u.startswith(("http://", "https://")):
                continue
            if any(x in u.lower() for x in ("example.com", "localhost", "127.0.0.1")):
                continue
            if u not in seen:
                seen.add(u)
                found.append(u)
                if len(found) >= MAX_LLMS_LINKS:
                    return found
    return found


def _safe_get(client: httpx.Client, url: str, accept: str, max_bytes: int = 250_000) -> dict[str, Any]:
    try:
        resp = client.get(
            url,
            headers={"User-Agent": USER_AGENT, "Accept": accept},
            follow_redirects=True,
        )
        raw = resp.content[:max_bytes]
        return {
            "ok": 200 <= resp.status_code < 300,
            "status": resp.status_code,
            "content_type": resp.headers.get("content-type", ""),
            "x_md_tokens": resp.headers.get("x-markdown-tokens", ""),
            "final_url": str(resp.url),
            "bytes": len(raw),
            "text": raw.decode("utf-8", errors="replace"),
            "error": "",
        }
    except Exception as exc:
        return {
            "ok": False,
            "status": None,
            "content_type": "",
            "x_md_tokens": "",
            "final_url": url,
            "bytes": 0,
            "text": "",
            "error": str(exc)[:180],
        }


def audit_one(target: dict[str, str], timeout: float = 10.0) -> dict[str, Any]:
    name = target["name"]
    category = target["category"]
    docs_url = target["docs_url"]
    parsed = urlparse(docs_url)
    origin = f"{parsed.scheme}://{parsed.netloc}"
    audited_at_utc = datetime.now(timezone.utc).isoformat()

    with httpx.Client(timeout=timeout) as client:
        html_r = _safe_get(client, docs_url, "text/html,application/xhtml+xml,*/*", max_bytes=350_000)
        md_r = _safe_get(client, docs_url, "text/markdown", max_bytes=200_000)
        robots_r = _safe_get(client, f"{origin}/robots.txt", "text/plain,*/*", max_bytes=50_000)
        llms_r = _safe_get(client, f"{origin}/llms.txt", "text/plain,text/markdown,*/*", max_bytes=120_000)
        if not (llms_r["ok"] and "text/html" not in llms_r["content_type"].lower()):
            sub_llms = _safe_get(client, docs_url.rstrip("/") + "/llms.txt", "text/plain,text/markdown,*/*", max_bytes=120_000)
            if sub_llms["ok"] and "text/html" not in sub_llms["content_type"].lower():
                llms_r = sub_llms
        llms_full_r = _safe_get(client, f"{origin}/llms-full.txt", "text/plain,text/markdown,*/*", max_bytes=40_000)
        mcp_r = _safe_get(client, f"{origin}/.well-known/mcp.json", "application/json,*/*", max_bytes=20_000)
        openapi_r = _safe_get(client, f"{origin}/openapi.json", "application/json,*/*", max_bytes=20_000)

        llms_sample = llms_r["text"].lstrip()[:160].lower()
        llms_found = (
            llms_r["ok"]
            and "text/html" not in llms_r["content_type"].lower()
            and not llms_sample.startswith(("<!doctype", "<html"))
            and len(llms_r["text"].strip()) > 25
        )
        llms_full_sample = llms_full_r["text"].lstrip()[:160].lower()
        llms_full_found = (
            llms_full_r["ok"]
            and "text/html" not in llms_full_r["content_type"].lower()
            and not llms_full_sample.startswith(("<!doctype", "<html"))
            and len(llms_full_r["text"].strip()) > 25
        )

        links_checked = 0
        dead_links = 0
        mcp_405_links = 0
        llms_dead_link_details: list[dict[str, Any]] = []
        llms_405_details: list[dict[str, Any]] = []
        if llms_found:
            sample_links = _extract_llms_links(llms_r["text"], llms_r["final_url"])
            links_checked = len(sample_links)
            for u in sample_links:
                pr = _safe_get(client, u, "text/html,text/markdown,*/*", max_bytes=4_000)
                if not pr["ok"]:
                    detail = {
                        "url": u,
                        "final_url": pr["final_url"],
                        "status": pr["status"],
                        "content_type": pr["content_type"],
                        "error": pr["error"],
                    }
                    # HTTP 405 on GET commonly indicates POST-only MCP / JSON-RPC endpoints,
                    # not a dead documentation link. Track separately without penalizing.
                    if pr["status"] == 405:
                        mcp_405_links += 1
                        llms_405_details.append(detail)
                    else:
                        dead_links += 1
                        llms_dead_link_details.append(detail)

    # Markdown negotiation
    md_sample = md_r["text"].lstrip()[:160].lower()
    supports_md = (
        md_r["ok"]
        and any(t in md_r["content_type"].lower() for t in ("text/markdown", "text/plain"))
        and not md_sample.startswith(("<!doctype", "<html"))
    )
    html_tokens = (html_r["bytes"] + 3) // 4 if html_r["bytes"] else 0
    md_hdr_tok = md_r["x_md_tokens"].strip()
    if supports_md:
        md_tokens_source = "x-markdown-tokens-header" if md_hdr_tok.isdigit() and int(md_hdr_tok) > 0 else "bytes_div_4_est"
        md_tokens = int(md_hdr_tok) if md_tokens_source == "x-markdown-tokens-header" else (md_r["bytes"] + 3) // 4
        token_savings_pct = round(max(0.0, (html_tokens - md_tokens) / html_tokens * 100.0), 1) if html_tokens > 0 else 0.0
    else:
        md_tokens_source = "none"
        md_tokens = 0
        token_savings_pct = 0.0

    # robots.txt
    search_blocked: list[str] = []
    training_blocked: list[str] = []
    if robots_r["ok"] and robots_r["text"].strip():
        statuses = parse_robots_for_bots(robots_r["text"])
        search_blocked = [b for b in SEARCH_AND_USER_BOTS if b in statuses and not statuses[b].allowed]
        training_blocked = [b for b in TRAINING_BOTS if b in statuses and not statuses[b].allowed]

    # No-JS readability
    readable = _strip_readable(html_r["text"]) if html_r["ok"] else ""
    visible_words = len(readable.split()) if readable else 0
    pre_blocks = len(re.findall(r"<pre\b", html_r["text"], flags=re.I)) if html_r["ok"] else 0
    js_shell_risk = bool(html_r["ok"] and visible_words < 80)

    has_mcp_json = bool(mcp_r["ok"] and ("json" in mcp_r["content_type"].lower() or mcp_r["text"].lstrip().startswith("{")))
    has_openapi = bool(openapi_r["ok"] and ("json" in openapi_r["content_type"].lower() or openapi_r["text"].lstrip().startswith("{")))
    waf_blocked = html_r["status"] in (401, 403, 406, 429)

    raw_waf_detail: dict[str, Any] | None = None
    if waf_blocked:
        raw_waf_detail = {
            "url": docs_url,
            "final_url": html_r["final_url"],
            "status": html_r["status"],
            "content_type": html_r["content_type"],
            "snippet": re.sub(r"\s+", " ", html_r["text"][:200]).strip(),
        }

    # Deterministic 0-100 Agent DX Heuristic Score (only when reachable HTTP 2xx)
    status_label = "ok" if html_r["ok"] else ("waf_blocked" if waf_blocked else "error")
    findings: list[str] = []
    score: int | None = None
    if html_r["ok"]:
        sc = 100
        if search_blocked:
            sc -= min(30, len(search_blocked) * 10)
            findings.append("SEARCH_BOTS_BLOCKED")
        if js_shell_risk:
            sc -= 22
            findings.append("JS_SHELL_RISK")
        if not supports_md:
            sc -= 10
            findings.append("NO_TEXT_MARKDOWN")
        if not llms_found:
            sc -= 8
            findings.append("LLMS_TXT_MISSING")
        elif dead_links > 0:
            sc -= min(20, dead_links * 6)
            findings.append("LLMS_DEAD_LINKS")
        if not has_mcp_json and not has_openapi:
            sc -= 4
            findings.append("NO_OPENAPI_OR_MCP")
        score = max(0, min(100, sc))
    elif waf_blocked:
        findings.append(f"HTTP_{html_r['status']}_WAF")
    else:
        findings.append("UNREACHABLE")

    return {
        "name": name,
        "category": category,
        "docs_url": docs_url,
        "final_url": html_r["final_url"],
        "status": status_label,
        "http_status": html_r["status"],
        "html_content_type": html_r["content_type"],
        "agent_dx_score": score,
        "supports_markdown": supports_md,
        "html_tokens_est": html_tokens,
        "markdown_tokens_est": md_tokens,
        "md_tokens_source": md_tokens_source,
        "token_savings_pct": token_savings_pct,
        "llms_txt_found": llms_found,
        "llms_url": llms_r["final_url"] if llms_found else "",
        "llms_full_found": llms_full_found,
        "llms_links_checked": links_checked,
        "llms_dead_links": dead_links,
        "llms_get_405_links": mcp_405_links,
        "visible_words_nojs": visible_words,
        "code_blocks_pre": pre_blocks,
        "js_shell_risk": js_shell_risk,
        "has_well_known_mcp": has_mcp_json,
        "has_openapi_json": has_openapi,
        "search_bots_blocked": "|".join(search_blocked),
        "training_bots_blocked": "|".join(training_blocked),
        "findings": "|".join(findings),
        "audited_at_utc": audited_at_utc,
        "user_agent": USER_AGENT,
        "llms_dead_link_details": llms_dead_link_details,
        "llms_405_details": llms_405_details,
        "raw_waf_detail": raw_waf_detail,
    }


def _write_verification_evidence(results: list[dict[str, Any]], generated_at: str) -> None:
    evidence_items: list[dict[str, Any]] = []
    for r in results:
        if r["raw_waf_detail"] or r["llms_dead_link_details"] or r["llms_405_details"]:
            evidence_items.append(
                {
                    "name": r["name"],
                    "category": r["category"],
                    "docs_url": r["docs_url"],
                    "llms_url": r["llms_url"],
                    "audited_at_utc": r["audited_at_utc"],
                    "user_agent": r["user_agent"],
                    "raw_waf_detail": r["raw_waf_detail"],
                    "llms_dead_link_details": r["llms_dead_link_details"],
                    "llms_405_details": r["llms_405_details"],
                }
            )

    (DATA_DIR / "verification-evidence.json").write_text(
        json.dumps(
            {
                "generated_at_utc": generated_at,
                "user_agent": USER_AGENT,
                "max_llms_links_sampled": MAX_LLMS_LINKS,
                "evidence_count": len(evidence_items),
                "items": evidence_items,
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    lines = [
        "# Raw Verification Evidence — WAF Blocks & Broken `/llms.txt` Links",
        "",
        f"- **Generated (UTC):** `{generated_at}`",
        f"- **User-Agent:** `{USER_AGENT}`",
        f"- **Sampling limit:** up to `{MAX_LLMS_LINKS}` links checked per `/llms.txt` (`MAX_LLMS_LINKS = {MAX_LLMS_LINKS}`)",
        "- **Scope note:** These are HTTP responses observed from this runner. An HTTP `403` to `OrnitoBot/1.0` does **not** prove verified OpenAI/Anthropic bot IP ranges are blocked.",
        "",
        "## 1. HTTP WAF Blocks (`401 / 403 / 406 / 429`)",
        "",
        "| SDK | Category | URL | Status | Content-Type | Audited At (UTC) | Snippet |",
        "| :--- | :--- | :--- | :---: | :--- | :--- | :--- |",
    ]
    waf_rows = [e for e in evidence_items if e["raw_waf_detail"]]
    if waf_rows:
        for e in waf_rows:
            w = e["raw_waf_detail"]
            snip = str(w.get("snippet", "")).replace("|", "\\|").replace("\n", " ")[:120]
            lines.append(
                f"| **{e['name']}** | {e['category']} | `{w['url']}` | `{w['status']}` | `{w['content_type']}` | `{e['audited_at_utc']}` | {snip} |"
            )
    else:
        lines.append("| *(none observed)* | — | — | — | — | — | — |")

    lines.extend(
        [
            "",
            "## 2. True Broken Sampled Links Inside `/llms.txt` (Non-2xx Excluding HTTP 405)",
            "",
            "| SDK | `/llms.txt` Source URL | Broken Link URL | Status | Error | Audited At (UTC) |",
            "| :--- | :--- | :--- | :---: | :--- | :--- |",
        ]
    )
    dead_rows = [e for e in evidence_items if e["llms_dead_link_details"]]
    if dead_rows:
        for e in dead_rows:
            for d in e["llms_dead_link_details"]:
                err = str(d.get("error", "")).replace("|", "\\|")
                st = d["status"] if d["status"] is not None else "ERR"
                lines.append(
                    f"| **{e['name']}** | `{e['llms_url']}` | `{d['url']}` | `{st}` | {err or '—'} | `{e['audited_at_utc']}` |"
                )
    else:
        lines.append("| *(none observed)* | — | — | — | — | — |")

    lines.extend(
        [
            "",
            "## 3. HTTP `405` Responses on `GET` (Likely `POST`-Only MCP Endpoints — **Not Penalized**)",
            "",
            "Earlier versions of this script flagged HTTP `405 Method Not Allowed` responses as broken links. Raw verification showed these are typically `POST`-only MCP/JSON-RPC endpoints. They are recorded here for transparency and carry `0` score penalty.",
            "",
            "| SDK | `/llms.txt` Source URL | Endpoint URL | Status | Audited At (UTC) |",
            "| :--- | :--- | :--- | :---: | :--- |",
        ]
    )
    m405_rows = [e for e in evidence_items if e["llms_405_details"]]
    if m405_rows:
        for e in m405_rows:
            for d in e["llms_405_details"]:
                lines.append(
                    f"| **{e['name']}** | `{e['llms_url']}` | `{d['url']}` | `{d['status']}` | `{e['audited_at_utc']}` |"
                )
    else:
        lines.append("| *(none observed)* | — | — | — | — |")

    lines.append("")
    (DATA_DIR / "verification-evidence.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    targets = json.loads(TARGETS_PATH.read_text(encoding="utf-8"))
    print(f"Auditing {len(targets)} global API/SDK docs live (max_workers=6)...")

    results: list[dict[str, Any]] = []
    with ThreadPoolExecutor(max_workers=6) as pool:
        futs = {pool.submit(audit_one, t): t for t in targets}
        for fut in as_completed(futs):
            res = fut.result()
            results.append(res)
            print(
                f"  {res['name']:<16} | {res['category']:<22} | {res['status']:<11} | "
                f"http={str(res['http_status']):<4} | score={str(res['agent_dx_score']):<4} | "
                f"md={res['supports_markdown']} | llms={res['llms_txt_found']} (dead={res['llms_dead_links']}/{res['llms_links_checked']})"
            )

    results.sort(key=lambda r: (r["category"], -(r["agent_dx_score"] if r["agent_dx_score"] is not None else -1), r["name"]))

    # Scalar columns only for clean CSV
    scalar_fields = [k for k in results[0].keys() if k not in ("llms_dead_link_details", "llms_405_details", "raw_waf_detail")]
    with (DATA_DIR / "sdk-bench-50.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=scalar_fields)
        w.writeheader()
        for r in results:
            w.writerow({k: r[k] for k in scalar_fields})

    by_cat: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in results:
        by_cat[r["category"]].append(r)

    cat_rows: list[dict[str, Any]] = []
    for cat, items in sorted(by_cat.items()):
        ok_items = [x for x in items if x["status"] == "ok" and x["agent_dx_score"] is not None]
        n_ok = len(ok_items)
        cat_rows.append(
            {
                "category": cat,
                "total": len(items),
                "reachable": n_ok,
                "waf_blocked": sum(1 for x in items if x["status"] == "waf_blocked"),
                "transport_errors": sum(1 for x in items if x["status"] == "error"),
                "mean_dx_score": round(sum(x["agent_dx_score"] for x in ok_items) / n_ok, 1) if n_ok else 0.0,
                "markdown_pct": round(sum(1 for x in ok_items if x["supports_markdown"]) / n_ok * 100.0, 1) if n_ok else 0.0,
                "llms_txt_pct": round(sum(1 for x in ok_items if x["llms_txt_found"]) / n_ok * 100.0, 1) if n_ok else 0.0,
                "llms_dead_links_sites": sum(1 for x in ok_items if x["llms_dead_links"] > 0),
                "js_shell_sites": sum(1 for x in ok_items if x["js_shell_risk"]),
            }
        )

    with (DATA_DIR / "category-summary.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(cat_rows[0].keys()))
        w.writeheader()
        w.writerows(cat_rows)

    all_ok = [r for r in results if r["status"] == "ok" and r["agent_dx_score"] is not None]
    generated_at = datetime.now(timezone.utc).isoformat()
    summary = {
        "total_sdks": len(results),
        "reachable": len(all_ok),
        "waf_blocked": sum(1 for r in results if r["status"] == "waf_blocked"),
        "transport_errors": sum(1 for r in results if r["status"] == "error"),
        "perfect_100_count": sum(1 for r in all_ok if r["agent_dx_score"] == 100),
        "mean_dx_score": round(sum(r["agent_dx_score"] for r in all_ok) / len(all_ok), 1) if all_ok else 0.0,
        "supports_markdown_count": sum(1 for r in all_ok if r["supports_markdown"]),
        "llms_txt_count": sum(1 for r in all_ok if r["llms_txt_found"]),
        "llms_dead_link_sites": sum(1 for r in all_ok if r["llms_dead_links"] > 0),
        "llms_get_405_sites": sum(1 for r in all_ok if r["llms_get_405_links"] > 0),
        "js_shell_sites": sum(1 for r in all_ok if r["js_shell_risk"]),
        "search_bots_blocked_sites": sum(1 for r in all_ok if r["search_bots_blocked"]),
        "max_llms_links_sampled": MAX_LLMS_LINKS,
    }

    (DATA_DIR / "sdk-bench-50.json").write_text(
        json.dumps(
            {
                "benchmark_version": "2026.12.25",
                "generated_at": generated_at,
                "user_agent": USER_AGENT,
                "methodology": "agent-readability HTTP signals (not live Claude Code / Cursor task execution)",
                "summary": summary,
                "categories": cat_rows,
                "sdks": results,
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    _write_verification_evidence(results, generated_at)
    print("\nSUMMARY:", json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
