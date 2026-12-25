# Launch Kit — Coding-Agent SDK Bench (`v2026.12.25`, Global)

## 1. Show HN
**Title:** `Show HN: We benchmarked 50 top API docs on how Claude Code & Cursor read them`

**Body:**
```text
Developers increasingly let Claude Code, Cursor, and Codex pick SDKs (Auth, DB, Payments, Email, AI Infra) directly from live docs. So we ran a polite, reproducible HTTP benchmark across 50 popular API/SDK docs (MIT, CSV/JSON):
https://github.com/emirflux/coding-agent-sdk-bench

Key findings from the live crawl (49/50 reachable, 0 network errors):
- 1 / 50 (Algolia) returned HTTP 403 WAF block to our polite crawler
- 1 / 49 (Convex) flagged JS-shell risk on raw no-JS HTML
- 8 / 49 had broken 404/403 links inside their live /llms.txt (Auth0: 2 dead, CockroachDB: 2 dead, Twilio: 2 dead, Better Auth: 1, Clerk: 1, Polar: 1, Resend: 1, OpenRouter: 1)
- 11 / 49 still don't support `Accept: text/markdown` negotiation (including Supabase, Appwrite, Prisma, PostHog, PayPal, Square, Adyen, Chargebee, Kinde, Descope, Lemon Squeezy)
- 14 / 50 hit 100/100 (WorkOS, SuperTokens, Turso, Neon, Creem, Loops, Plunk, Novu, Knock, Tavily, Exa, Firecrawl, Cloudflare, Vercel)

Reproduce it yourself (`python bench/run_sdk_docs_bench.py`) or test your own docs live at https://ornitorank.me/tools/agent-docs-qa.
PRs welcome to add more SDKs or re-run after fixes!
```

## 2. X / Twitter Thread (Tag Audited DevRel Teams Politely)
1. `We tested 50 top API/SDK docs (Auth, DB, Payments, Email, AI Infra) on how cleanly Claude Code & Cursor actually read them. Full CSV/JSON + reproducible script inside 🧵`
2. `Surprises from the live crawl:\n• Algolia: HTTP 403 WAF block\n• Convex: JS-shell risk on raw HTML\n• Lemon Squeezy: no text/markdown AND no /llms.txt\n• 8 docs have broken links inside /llms.txt (Auth0, CockroachDB, Twilio, Clerk, Polar, Resend, Better Auth, OpenRouter)`
3. `11 major docs still don't negotiate Accept: text/markdown (Supabase, PostHog, Prisma, Appwrite, PayPal, Square, Adyen, Chargebee, Kinde, Descope, Lemon Squeezy) — forcing coding agents to burn extra context tokens on HTML wrappers.`
4. `100/100 Agent DX leaders: WorkOS, SuperTokens, Turso, Neon, Creem, Loops, Plunk, Novu, Knock, Tavily, Exa, Firecrawl, Cloudflare, Vercel.`
5. `Full benchmark (MIT): https://github.com/emirflux/coding-agent-sdk-bench\nRe-test your docs free in 10s: https://ornitorank.me/tools/agent-docs-qa`

## 3. Dev.to Article (`devtools`, `ai`, `claude`, `opensource`)
**Title:** `I Benchmarked 50 Top API Docs for Claude Code & Cursor Readability (8 Had Broken /llms.txt Links)`

## 4. Reddit (`r/ClaudeAI`, `r/cursor`, `r/SaaS`, `r/webdev`)
**Title:** `We tested 50 popular API/SDK docs for coding-agent readability (text/markdown, broken /llms.txt links, WAF 403s) — open CSV/JSON + reproducible script`
