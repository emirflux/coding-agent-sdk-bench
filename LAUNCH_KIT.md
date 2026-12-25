# Launch Kit — Coding-Agent SDK Bench (`v2026.12.25`, Global)

> **Important Hacker News Reminder:** HN asks founders not to submit AI-generated or AI-edited text. Use the facts below as a **research outline** and rewrite your Show HN title, post, and replies in your own natural voice.

## 1. Show HN (Outline — Rewrite in Your Own Words)
**Title ideas (plain, understated, no hype):**
- `Show HN: A benchmark of API documentation for coding agents`
- `Show HN: Measuring HTTP readability signals across 50 API docs`

**Key verified facts to mention (`2026-12-25 UTC`, `OrnitoBot/1.0`):**
- Repo: `https://github.com/emirflux/coding-agent-sdk-bench` (MIT, reproducible Python script, CSV/JSON + raw HTTP evidence)
- Methodology: `METHODOLOGY.md` (explicitly NOT live Claude Code / Cursor task execution — deterministic agent-readability HTTP signals)
- `49 / 50` returned HTTP `200` (`0` transport/network errors)
- `1 / 50` (`Algolia` at `https://www.algolia.com/doc`) returned HTTP `403` Cloudflare challenge to `OrnitoBot/1.0` (note: does not prove verified OpenAI/Anthropic bot IP ranges are blocked)
- `1 / 49` (`Convex`, score `74/100`) returned `JS_SHELL_RISK` (only 3 visible words in raw no-JS HTML)
- `11 / 49` (`22.4%`) did not negotiate `Accept: text/markdown` (Supabase, Appwrite, Prisma, PostHog, PayPal, Square, Adyen, Chargebee, Kinde, Descope, Lemon Squeezy)
- `3 / 49` had true non-405 broken links in our up-to-8-link `/llms.txt` sample:
  - CockroachDB: 2× `404` (`/download/`, `/pricing.json`)
  - Polar: 1× `404` (`/docs/package.json`)
  - Square: 1× `503` (`/docs/build-basics/common-api-patterns/idempotency`)
- We caught and **excluded** `6` sites (`8` endpoints: Clerk, Auth0, Better Auth, Resend, Twilio, OpenRouter) returning `HTTP 405` on `GET` because those are likely `POST`-only MCP endpoints — logged separately in `data/verification-evidence.md` with zero penalty.
- `18 / 49` scored `100/100` on the HTTP heuristics (mean `94.4`).
- Payments & Billing averaged lowest (`89.8`, `50%` `text/markdown`); Email & Notifications led Markdown (`100%`).
- Free self-test: `https://ornitorank.me/tools/agent-docs-qa?utm_source=hn&utm_medium=show_hn`

## 2. X / Twitter Thread (Tag Audited DevRel Teams Politely)
1. `We tested HTTP agent-readability signals across 50 popular API/SDK docs (Auth, DB, Payments, Email, AI Infra). Full CSV/JSON, raw HTTP logs & reproducible script inside 🧵`
2. `Verified findings (2026-12-25 UTC, 49/50 reachable, 0 transport errors):\n• Algolia: HTTP 403 WAF challenge to OrnitoBot/1.0\n• Convex: JS-shell risk (3 visible words, no JS)\n• 3 sites had non-405 errors in /llms.txt sample (CockroachDB 2x 404, Polar 1x 404, Square 1x 503)`
3. `Methodology catch we're proud of: 6 docs (Clerk, Auth0, Better Auth, Resend, Twilio, OpenRouter) returned HTTP 405 on GET to MCP endpoints inside /llms.txt. We excluded 405s from dead-link penalties because they're POST-only MCP endpoints.`
4. `11 / 49 docs still lack Accept: text/markdown (Supabase, PostHog, Prisma, Appwrite, PayPal, Square, Adyen, Chargebee, Kinde, Descope, Lemon Squeezy). Payments & Billing averaged lowest (89.8, 50% Markdown).`
5. `Full data + METHODOLOGY.md + raw verification evidence:\nhttps://github.com/emirflux/coding-agent-sdk-bench\nTest your own docs free: https://ornitorank.me/tools/agent-docs-qa`

## 3. Dev.to Article (`devtools`, `ai`, `documentation`, `opensource`)
**Title:** `What We Learned Auditing HTTP Agent-Readability Across 50 API Docs (Including Our 405 Mistake)`

## 4. Reddit (`r/webdev`, `r/ClaudeAI`, `r/cursor`, `r/SaaS`)
**Title:** `I measured HTTP readability signals across 50 popular API docs (text/markdown, /llms.txt link health, WAF 403s) — open CSV/JSON + raw logs`
