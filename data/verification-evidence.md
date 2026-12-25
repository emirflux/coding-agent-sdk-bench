# Raw Verification Evidence — WAF Blocks & Broken `/llms.txt` Links

- **Generated (UTC):** `2026-12-25T09:51:39.242898+00:00`
- **User-Agent:** `OrnitoBot/1.0 (+https://ornitorank.me/bot)`
- **Sampling limit:** up to `8` links checked per `/llms.txt` (`MAX_LLMS_LINKS = 8`)
- **Scope note:** These are HTTP responses observed from this runner. An HTTP `403` to `OrnitoBot/1.0` does **not** prove verified OpenAI/Anthropic bot IP ranges are blocked.

## 1. HTTP WAF Blocks (`401 / 403 / 406 / 429`)

| SDK | Category | URL | Status | Content-Type | Audited At (UTC) | Snippet |
| :--- | :--- | :--- | :---: | :--- | :--- | :--- |
| **Algolia** | Scraping & AI Infra | `https://www.algolia.com/doc` | `403` | `text/html; charset=UTF-8` | `2026-12-25T09:51:08.895793+00:00` | <!DOCTYPE html><html lang="en-US"><head><title>Just a moment...</title><meta http-equiv="Content-Type" content="text/htm |

## 2. True Broken Sampled Links Inside `/llms.txt` (Non-2xx Excluding HTTP 405)

| SDK | `/llms.txt` Source URL | Broken Link URL | Status | Error | Audited At (UTC) |
| :--- | :--- | :--- | :---: | :--- | :--- |
| **CockroachDB** | `https://www.cockroachlabs.com/llms.txt` | `https://www.cockroachlabs.com/download/` | `404` | — | `2026-12-25T09:50:10.515203+00:00` |
| **CockroachDB** | `https://www.cockroachlabs.com/llms.txt` | `https://www.cockroachlabs.com/pricing.json` | `404` | — | `2026-12-25T09:50:10.515203+00:00` |
| **Polar** | `https://polar.sh/docs/llms.txt` | `https://polar.sh/docs/package.json` | `404` | — | `2026-12-25T09:50:22.207682+00:00` |
| **Square** | `https://developer.squareup.com/llms.txt` | `https://developer.squareup.com/docs/build-basics/common-api-patterns/idempotency` | `503` | — | `2026-12-25T09:50:31.730628+00:00` |

## 3. HTTP `405` Responses on `GET` (Likely `POST`-Only MCP Endpoints — **Not Penalized**)

Earlier versions of this script flagged HTTP `405 Method Not Allowed` responses as broken links. Raw verification showed these are typically `POST`-only MCP/JSON-RPC endpoints. They are recorded here for transparency and carry `0` score penalty.

| SDK | `/llms.txt` Source URL | Endpoint URL | Status | Audited At (UTC) |
| :--- | :--- | :--- | :---: | :--- |
| **Clerk** | `https://clerk.com/llms.txt` | `https://mcp.clerk.com/mcp` | `405` | `2026-12-25T09:49:46.275833+00:00` |
| **Auth0** | `https://auth0.com/llms.txt` | `https://auth0.com/docs/mcp` | `405` | `2026-12-25T09:49:46.278526+00:00` |
| **Auth0** | `https://auth0.com/llms.txt` | `https://mcp.auth0.com/mcp/management` | `405` | `2026-12-25T09:49:46.278526+00:00` |
| **Better Auth** | `https://better-auth.com/llms.txt` | `https://mcp.better-auth.com/mcp` | `405` | `2026-12-25T09:49:46.279566+00:00` |
| **Resend** | `https://resend.com/llms.txt` | `https://mcp.resend.com/mcp` | `405` | `2026-12-25T09:50:42.459658+00:00` |
| **Twilio** | `https://www.twilio.com/llms.txt` | `https://www.twilio.com/.well-known/mcp` | `405` | `2026-12-25T09:50:57.084312+00:00` |
| **Twilio** | `https://www.twilio.com/llms.txt` | `https://mcp.twilio.com/docs` | `405` | `2026-12-25T09:50:57.084312+00:00` |
| **OpenRouter** | `https://openrouter.ai/llms.txt` | `https://openrouter.ai/docs/mcp` | `405` | `2026-12-25T09:51:16.071266+00:00` |
