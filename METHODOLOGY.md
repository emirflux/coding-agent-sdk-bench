# Methodology & Scope (`coding-agent-sdk-bench`)

## 1. What This Benchmark Measures (and What It Does Not)

This benchmark measures **deterministic agent-readability HTTP signals** served by 50 public API and SDK documentation sites, crawled using:

- **User-Agent:** `OrnitoBot/1.0 (+https://ornitorank.me/bot)`
- **Script:** [`bench/run_sdk_docs_bench.py`](bench/run_sdk_docs_bench.py)
- **Targets:** [`scripts/sdk_targets.json`](scripts/sdk_targets.json)

> **Important scope boundary:** This benchmark does **NOT** run Claude Code, Cursor, Codex, or Windsurf on live coding tasks. It does **NOT** prove whether a coding agent fails a task or switches SDKs because of any individual HTTP signal. It measures HTTP accessibility, Markdown content negotiation, `/llms.txt` link health, `robots.txt` policies, no-JS HTML prose density, and machine-readable spec discovery.

---

## 2. Agent DX Heuristic Score Formula (0–100)

Only documentation endpoints returning an HTTP `2xx` status receive a numeric score (`agent_dx_score`). WAF-blocked (`401`, `403`, `406`, `429`) and unreachable targets receive `null` (`—`).

Every reachable doc starts at **100** and applies the following deterministic deductions:

| Signal | Condition | Penalty | Max Penalty | Finding Code |
| :--- | :--- | :---: | :---: | :--- |
| **AI search / user bots in `robots.txt`** | Blocks any of `OAI-SearchBot`, `ChatGPT-User`, `PerplexityBot`, `Claude-SearchBot`, `Claude-User` | `−10` per bot | `−30` | `SEARCH_BOTS_BLOCKED` |
| **No-JS readable content** | Raw HTML (scripts/styles/SVGs stripped) contains `< 80` visible words | `−22` | `−22` | `JS_SHELL_RISK` |
| **Markdown content negotiation** | `Accept: text/markdown` does not return non-HTML `text/markdown` or `text/plain` | `−10` | `−10` | `NO_TEXT_MARKDOWN` |
| **`/llms.txt` presence** | Neither `<origin>/llms.txt` nor `<docs_url>/llms.txt` returns a valid non-HTML manifest (>25 chars) | `−8` | `−8` | `LLMS_TXT_MISSING` |
| **Broken `/llms.txt` links** | Up to **8 sampled links** from `/llms.txt` return non-`2xx` or error (**excluding HTTP `405`**, which typically indicates `POST`-only MCP endpoints) | `−6` per dead link | `−20` | `LLMS_DEAD_LINKS` |
| **OpenAPI / MCP discovery** | Neither `/.well-known/mcp.json` nor `/openapi.json` returns JSON (`2xx`) | `−4` | `−4` | `NO_OPENAPI_OR_MCP` |

A score of **`100/100`** means zero deductions on these specific HTTP heuristics — it does **not** mean a documentation site is flawless for every coding agent.

---

## 3. Sampling, Estimation & WAF Caveats

1. **`/llms.txt` link sampling (`MAX_LLMS_LINKS = 8`) & HTTP `405` exclusion:** Large manifests can contain hundreds of links. This runner checks at most the **first 8 unique links** extracted per `/llms.txt`. Zero dead links means *0 broken links in the 8-link sample*, not guaranteed health across the entire manifest. Links returning HTTP **`405 Method Not Allowed`** on `GET` (typically `POST`-only MCP/JSON-RPC endpoints such as `mcp.clerk.com/mcp` or `mcp.resend.com/mcp`) are logged separately in [`data/verification-evidence.md`](data/verification-evidence.md) and carry **zero score penalty**.
2. **Token savings estimate:** When a server sends an `x-markdown-tokens` response header, that integer is used directly (`md_tokens_source = "x-markdown-tokens-header"`). Otherwise, both HTML and Markdown token counts fall back to a rough `ceil(bytes / 4)` heuristic (`md_tokens_source = "bytes_div_4_est"`), not a model-specific BPE tokenizer.
3. **Reachable vs. WAF vs. Transport errors:**
   - **Reachable (`ok`):** Returned HTTP `2xx`.
   - **WAF blocked (`waf_blocked`):** Returned HTTP `401`, `403`, `406`, or `429`.
   - **Transport/network error (`error`):** Socket, DNS, TLS, or timeout exception.
4. **WAF `403` caveat:** An HTTP `403` returned to `OrnitoBot/1.0` indicates strict bot filtering against an unrecognized crawler; it does **not** prove verified OpenAI, Anthropic, or Perplexity bot IP ranges are blocked.
5. **Raw verification evidence:** Exact URLs, UTC timestamps, `User-Agent`, HTTP status codes, and snippets for every WAF block and broken `/llms.txt` link are published in [`data/verification-evidence.md`](data/verification-evidence.md) and [`data/verification-evidence.json`](data/verification-evidence.json).

---

## 4. Reproduce Locally

```bash
pip install ornitorank httpx
python bench/run_sdk_docs_bench.py
python scripts/generate_charts.py
```

Contributions adding new APIs/SDKs or updating moved `docs_url` paths are welcome via PR ([CONTRIBUTING.md](CONTRIBUTING.md)).
