**English** · [简体中文](README.zh-CN.md)

# Coding-Agent SDK Bench (`v2026.12.25`)

**Live benchmark of 50 top API/SDK docs across Auth, Database, Payments, Email & AI Infra — measuring how cleanly Claude Code, Cursor, Codex, and Windsurf actually read them.**

- **Developers don't Google SDKs anymore — coding agents pick them.** If your docs return WAF 403s, empty JS shells, dead `/llms.txt` links, or bloated HTML instead of Markdown, agents stall, hallucinate outdated APIs, and switch to a rival SDK.
- **49 / 50 reachable** (`0` network errors, live `OrnitoBot/1.0` crawl on `2026-12-25`):
  - **1 / 50 (`Algolia`)** returned **HTTP 403 WAF block**.
  - **1 / 49 (`Convex`, 74/100)** triggered **`JS_SHELL_RISK`** on raw no-JS HTML.
  - **8 / 49 (16.3%)** have **broken links inside `/llms.txt`** — `Auth0` (`2`), `CockroachDB` (`2`), `Twilio` (`2`), `Better Auth` (`1`), `Clerk` (`1`), `Polar` (`1`), `Resend` (`1`), `OpenRouter` (`1`).
  - **11 / 49 (22.4%)** still lack **`Accept: text/markdown`** negotiation — `Supabase`, `Appwrite`, `Prisma`, `PostHog`, `PayPal`, `Square`, `Adyen`, `Chargebee`, `Kinde`, `Descope`, `Lemon Squeezy`.
  - **Payments & Billing** scored lowest overall (`90.4` mean, only **50%** `text/markdown`); **Email & Notifications** led Markdown adoption (**100%**).

**Download Data:** [`sdk-bench-50.csv`](data/sdk-bench-50.csv) · [`sdk-bench-50.json`](data/sdk-bench-50.json) · [`category-summary.csv`](data/category-summary.csv)  
**Re-test your own docs free:** [ornitorank.me/tools/agent-docs-qa](https://ornitorank.me/tools/agent-docs-qa?utm_source=github&utm_medium=coding_agent_sdk_bench) · **Powered by:** [OrnitoRank (MIT)](https://github.com/emirflux/ornitorank)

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

| Category | Total | Reachable | WAF Blocked | Mean DX Score | `text/markdown` % | `/llms.txt` % | Sites w/ Dead Links |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Scraping & AI Infra** | 10 | 9 | **1** | **97.3** | 88.9% | 100.0% | 1 |
| **Email & Notifications** | 10 | 10 | 0 | **95.8** | **100.0%** | 90.0% | 2 |
| **Auth** | 10 | 10 | 0 | **92.8** | 80.0% | 100.0% | 3 |
| **Database & Backend** | 10 | 10 | 0 | **91.6** | 70.0% | 100.0% | 1 |
| **Payments & Billing** | 10 | 10 | 0 | **90.4** | **50.0%** | 90.0% | 1 |

---

## 2. Notable Gaps vs. 100/100 Leaders

<p align="center">
  <a href="https://ornitorank.me/tools/agent-docs-qa?utm_source=github&utm_medium=coding_agent_sdk_bench_gap">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="assets/sdk-leaderboard-gaps-dark.svg">
      <img src="assets/sdk-leaderboard-gaps-light.svg" width="960" alt="API/SDK Agent DX Score: Lowest Gaps vs Leaders (Dec 2026)">
    </picture>
  </a>
</p>

| SDK / API | Category | Status | Score | `text/markdown` | `/llms.txt` (Dead) | Key Finding(s) |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **Algolia** | Scraping & AI Infra | `waf_blocked` | — | No | No | `HTTP_403_WAF` |
| **Convex** | Database & Backend | `ok` | **74** | Yes | Yes (0) | `JS_SHELL_RISK` |
| **Lemon Squeezy** | Payments & Billing | `ok` | **78** | No | No | `NO_TEXT_MARKDOWN`, `LLMS_TXT_MISSING` |
| **Auth0** | Auth | `ok` | **84** | Yes | Yes (**2 dead**) | `LLMS_DEAD_LINKS` |
| **CockroachDB** | Database & Backend | `ok` | **84** | Yes | Yes (**2 dead**) | `LLMS_DEAD_LINKS` |
| **Descope / Kinde** | Auth | `ok` | **86** | No | Yes (0) | `NO_TEXT_MARKDOWN` |
| **Adyen / Chargebee / PayPal / Square** | Payments & Billing | `ok` | **86** | No | Yes (0) | `NO_TEXT_MARKDOWN` |
| **SendGrid** | Email & Notifications | `ok` | **88** | Yes | No | `LLMS_TXT_MISSING` |
| **Twilio** | Email & Notifications | `ok` | **88** | Yes | Yes (**2 dead**) | `LLMS_DEAD_LINKS` |
| **Better Auth** | Auth | `ok` | **90** | Yes | Yes (**1 dead**) | `LLMS_DEAD_LINKS` |
| **Supabase / Appwrite / Prisma / PostHog** | DB / Infra | `ok` | **90** | No | Yes (0) | `NO_TEXT_MARKDOWN` |
| **Clerk / Resend / Polar / OpenRouter** | Auth / Email / Pay / AI | `ok` | **94** | Yes | Yes (**1 dead**) | `LLMS_DEAD_LINKS` |

**100 / 100 Leaders (`14`):** `WorkOS`, `SuperTokens`, `Turso`, `Neon`, `Creem`, `Loops`, `Plunk`, `Novu`, `Knock`, `Tavily`, `Exa`, `Firecrawl`, `Cloudflare`, `Vercel`.

> **Honesty caveat:** An HTTP 403 returned to `OrnitoBot/1.0` flags strict bot protection — it does not prove verified OpenAI/Anthropic IP ranges are blocked. Always confirm live hits with zero-cookie Edge telemetry.

---

## 3. Reproduce in One Command

```bash
pip install ornitorank httpx
python bench/run_sdk_docs_bench.py
python scripts/generate_charts.py
```

Add your own API docs or re-run after fixing a dead link: [CONTRIBUTING.md](CONTRIBUTING.md).

## Related Ecosystem

- **[`emirflux/open-geo-benchmarks`](https://github.com/emirflux/open-geo-benchmarks)** — Reproducible GEO Engine benchmark + 10,344-domain index
- **[`emirflux/ornitorank`](https://github.com/emirflux/ornitorank)** — MIT CI gate, zero-hallucination fix compiler & 10-tool MCP server
- **[`emirflux/slimdom`](https://github.com/emirflux/slimdom)** — 3.2 MB Rust CLI + MCP compressing bloated HTML by 90–97%
- **License:** [MIT License](LICENSE)
