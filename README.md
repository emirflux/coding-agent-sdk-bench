**English** · [简体中文](README.zh-CN.md) · [Interactive Explorer (Pages)](https://emirflux.github.io/coding-agent-sdk-bench/) · [Methodology](METHODOLOGY.md) · [Raw Evidence](data/verification-evidence.md)

# Coding-Agent SDK Bench (`v2026.12.25`)

**Open, reproducible benchmark measuring deterministic agent-readability HTTP signals across 50 popular API/SDK documentation sites (Auth, Database, Payments, Email & AI Infra).**

> **Scope note:** This benchmark measures **HTTP accessibility & readability signals** (`OrnitoBot/1.0`, live crawl on `2026-12-25 UTC`). It does **not** run Claude Code, Cursor, or Codex on live coding tasks, and makes no causal claim that agents fail or switch SDKs solely because of these scores. See [`METHODOLOGY.md`](METHODOLOGY.md) for the exact heuristic formula and sampling limits.

- **49 / 50 reachable HTTP `200`** (**`0` transport/network errors**, `1` HTTP `403` WAF block):
  - **1 / 50 (`Algolia`)** returned **HTTP `403` WAF challenge** (`Just a moment...`) to `OrnitoBot/1.0`. *(Does not prove verified OpenAI/Anthropic bot IP ranges are blocked.)*
  - **1 / 49 (`Convex`, `74/100`)** triggered **`JS_SHELL_RISK`** (`3` visible words in raw no-JS HTML).
  - **11 / 49 (`22.4%`)** do not negotiate **`Accept: text/markdown`** — `Supabase`, `Appwrite`, `Prisma`, `PostHog`, `PayPal`, `Square`, `Adyen`, `Chargebee`, `Kinde`, `Descope`, `Lemon Squeezy`.
  - **3 / 49 (`6.1%`)** returned **non-`405` broken links** inside our up-to-8-link `/llms.txt` sample:
    - **`CockroachDB`**: 2× `HTTP 404` (`/download/`, `/pricing.json`)
    - **`Polar`**: 1× `HTTP 404` (`/docs/package.json`)
    - **`Square`**: 1× `HTTP 503` (`/docs/build-basics/common-api-patterns/idempotency`)
  - **6 / 49 (`12.2%`)** returned **`HTTP 405 Method Not Allowed`** on `GET` to likely `POST`-only MCP endpoints inside `/llms.txt` (`Clerk`, `Auth0`, `Better Auth`, `Resend`, `Twilio`, `OpenRouter`) — **excluded from dead-link penalties (`0` deduction)** and listed transparently in [`data/verification-evidence.md`](data/verification-evidence.md).
  - **Payments & Billing** averaged lowest overall (**`89.8`**, **50%** `text/markdown`); **Email & Notifications** led Markdown adoption (**100%**).

**Download Data:** [`sdk-bench-50.csv`](data/sdk-bench-50.csv) · [`sdk-bench-50.json`](data/sdk-bench-50.json) · [`category-summary.csv`](data/category-summary.csv) · [`verification-evidence.md`](data/verification-evidence.md)  
**Test your own docs free:** [ornitorank.me/tools/agent-docs-qa](https://ornitorank.me/tools/agent-docs-qa?utm_source=github&utm_medium=coding_agent_sdk_bench) · **Powered by:** [OrnitoRank (MIT)](https://github.com/emirflux/ornitorank)

---

## 1. Readiness by Category

<p align="center">
  <a href="https://ornitorank.me/tools/agent-docs-qa?utm_source=github&utm_medium=coding_agent_sdk_bench_cat">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="assets/sdk-category-readiness-dark.svg">
      <img src="assets/sdk-category-readiness-light.svg" width="960" alt="Coding-Agent SDK Docs Readiness by Category (Dec 2026)">
    </picture>
  </a>
</p>

| Category | Total | Reachable | WAF Blocked | Transport Errors | Mean DX Score | `text/markdown` % | `/llms.txt` % | Sites w/ Dead Links (non-405) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Scraping & AI Infra** | 10 | 9 | **1** | 0 | **98.0** | 88.9% | 100.0% | 0 |
| **Email & Notifications** | 10 | 10 | 0 | 0 | **97.6** | **100.0%** | 90.0% | 0 |
| **Auth** | 10 | 10 | 0 | 0 | **95.2** | 80.0% | 100.0% | 0 |
| **Database & Backend** | 10 | 10 | 0 | 0 | **91.6** | 70.0% | 100.0% | 1 |
| **Payments & Billing** | 10 | 10 | 0 | 0 | **89.8** | **50.0%** | 90.0% | 2 |

---

## 2. Notable Gaps vs. 100/100 Heuristic Leaders

<p align="center">
  <a href="https://ornitorank.me/tools/agent-docs-qa?utm_source=github&utm_medium=coding_agent_sdk_bench_gap">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="assets/sdk-leaderboard-gaps-dark.svg">
      <img src="assets/sdk-leaderboard-gaps-light.svg" width="960" alt="API/SDK Agent DX Score: Lowest Gaps vs Leaders (Dec 2026)">
    </picture>
  </a>
</p>

| SDK / API | Category | Status | Score | `text/markdown` | `/llms.txt` (Dead / 405) | Key Finding(s) |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **Algolia** | Scraping & AI Infra | `waf_blocked` | — | No | No | `HTTP_403_WAF` |
| **Convex** | Database & Backend | `ok` | **74** | Yes | Yes (0 / 0) | `JS_SHELL_RISK`, `NO_OPENAPI_OR_MCP` |
| **Lemon Squeezy** | Payments & Billing | `ok` | **78** | No | No | `NO_TEXT_MARKDOWN`, `LLMS_TXT_MISSING`, `NO_OPENAPI_OR_MCP` |
| **Square** | Payments & Billing | `ok` | **80** | No | Yes (**1× 503** / 0) | `NO_TEXT_MARKDOWN`, `LLMS_DEAD_LINKS`, `NO_OPENAPI_OR_MCP` |
| **CockroachDB** | Database & Backend | `ok` | **84** | Yes | Yes (**2× 404** / 0) | `LLMS_DEAD_LINKS`, `NO_OPENAPI_OR_MCP` |
| **Descope / Kinde** | Auth | `ok` | **86** | No | Yes (0 / 0) | `NO_TEXT_MARKDOWN`, `NO_OPENAPI_OR_MCP` |
| **Adyen / Chargebee / PayPal** | Payments & Billing | `ok` | **86** | No | Yes (0 / 0) | `NO_TEXT_MARKDOWN`, `NO_OPENAPI_OR_MCP` |
| **SendGrid** | Email & Notifications | `ok` | **88** | Yes | No | `LLMS_TXT_MISSING`, `NO_OPENAPI_OR_MCP` |
| **Supabase / Appwrite / Prisma / PostHog** | DB / Infra | `ok` | **90** | No | Yes (0 / 0) | `NO_TEXT_MARKDOWN` |
| **Polar** | Payments & Billing | `ok` | **94** | Yes | Yes (**1× 404** / 0) | `LLMS_DEAD_LINKS` |

**`100 / 100` on HTTP Heuristics (`18`):** `Clerk`, `SuperTokens`, `WorkOS`, `Neon`, `Turso`, `Knock`, `Loops`, `Novu`, `Plunk`, `Resend`, `Twilio`, `Creem`, `Cloudflare`, `Exa`, `Firecrawl`, `OpenRouter`, `Tavily`, `Vercel`.

> **Scoring transparency:** `100/100` means zero deductions on the 6 HTTP heuristics documented in [`METHODOLOGY.md`](METHODOLOGY.md) — not universal perfection across all coding agents. `/llms.txt` checks up to **8 sampled links**, and token savings fall back to `ceil(bytes / 4)` when `x-markdown-tokens` is absent.

---

## 3. Reproduce in One Command

### Zero-Install Node CLI (`packages/agent-docs-check`)

```bash
npx agent-docs-check https://docs.stripe.com
npx agent-docs-check https://supabase.com/docs --json
```

*(Zero dependencies, Node 18+. Source lives in [`packages/agent-docs-check/`](packages/agent-docs-check/) — excludes `HTTP 405` POST-only MCP endpoints from dead-link penalties.)*

### Full 50-SDK Python Benchmark

```bash
pip install ornitorank httpx
python bench/run_sdk_docs_bench.py
python scripts/generate_charts.py
```

Add your own API docs or re-run after fixing a dead link: [CONTRIBUTING.md](CONTRIBUTING.md).

## GitHub Action (CI Gate for Your Docs)

Add deterministic HTTP agent-readability checks to any PR or schedule:

```yaml
- uses: emirflux/coding-agent-sdk-bench@main
  with:
    docs-url: https://docs.yourcompany.com
    min-score: "80"
    fail-on-waf: "true"
    fail-on-js-shell: "true"
```

## Related Ecosystem

- **[`emirflux/open-geo-benchmarks`](https://github.com/emirflux/open-geo-benchmarks)** — Reproducible GEO Engine benchmark + 10,344-domain index
- **[`emirflux/ornitorank`](https://github.com/emirflux/ornitorank)** — MIT CI gate, zero-hallucination fix compiler & 10-tool MCP server
- **[`emirflux/slimdom`](https://github.com/emirflux/slimdom)** — 3.2 MB Rust CLI + MCP compressing bloated HTML by 90–97%
- **License:** [MIT License](LICENSE)
