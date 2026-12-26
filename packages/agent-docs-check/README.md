# agent-docs-check

Zero-dependency CLI to audit any API/SDK documentation URL for deterministic **HTTP agent-readability signals** used by coding agents (`Claude Code`, `Cursor`, `Codex`) and search crawlers.

## Quick Start

```bash
npx agent-docs-check https://docs.stripe.com
npx agent-docs-check https://supabase.com/docs --json
```

## What It Checks (0–100 Deterministic Score)

1. **HTTP Access & WAF Detection (`20 pts`):** Flags HTTP 403/429 or Cloudflare challenge pages.
2. **No-JS Content Density (`20 pts`):** Counts visible words in raw server HTML to catch empty JS shells.
3. **`Accept: text/markdown` Negotiation (`25 pts`):** Verifies whether requesting `text/markdown` returns clean Markdown instead of full HTML (plus byte delta).
4. **`/llms.txt` Discovery (`20 pts`):** Checks both `<target>/llms.txt` and `<origin>/llms.txt` and rejects HTML fallbacks.
5. **Sampled `/llms.txt` Link Integrity (`15 pts`):** Tests sampled links (`--sample 10`) and excludes `HTTP 405` POST-only MCP endpoints with `0` penalty.

## Benchmark & Web UI

- **50-SDK Open Benchmark:** [github.com/emirflux/coding-agent-sdk-bench](https://github.com/emirflux/coding-agent-sdk-bench)
- **Live 50-SDK Directory:** [ornitorank.me/sdk](https://ornitorank.me/sdk)
- **Web Audit & CI Gate:** [ornitorank.me/tools/agent-docs-qa](https://ornitorank.me/tools/agent-docs-qa)

## License

MIT © 2026 OrnitoRank
