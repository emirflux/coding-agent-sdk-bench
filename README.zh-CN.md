[English](README.md) · **简体中文**

# Coding-Agent SDK Bench (`v2026.12.25`)

**实时基准测试 50 个全球热门 API/SDK 文档（Auth、数据库、支付、邮件、AI 基础设施），衡量 Claude Code、Cursor、Codex 与 Windsurf 读取它们的真实顺畅度。**

- **49 / 50 可达**（`0` 网络错误，`2026-12-25` `OrnitoBot/1.0` 实时采集）：
  - **1 / 50（`Algolia`）** 返回 **HTTP 403 WAF 拦截**。
  - **1 / 49（`Convex`，74/100）** 纯 HTML 触发 **`JS_SHELL_RISK`**。
  - **8 / 49 (16.3%)** 的 `/llms.txt` **内部存在死链**：`Auth0`（2）、`CockroachDB`（2）、`Twilio`（2）、`Better Auth`（1）、`Clerk`（1）、`Polar`（1）、`Resend`（1）、`OpenRouter`（1）。
  - **11 / 49 (22.4%)** 仍不支持 **`Accept: text/markdown`**：`Supabase`、`Appwrite`、`Prisma`、`PostHog`、`PayPal`、`Square`、`Adyen`、`Chargebee`、`Kinde`、`Descope`、`Lemon Squeezy`。
  - **14 家满分 100/100**：`WorkOS`、`SuperTokens`、`Turso`、`Neon`、`Creem`、`Loops`、`Plunk`、`Novu`、`Knock`、`Tavily`、`Exa`、`Firecrawl`、`Cloudflare`、`Vercel`。

**数据下载：** [`sdk-bench-50.csv`](data/sdk-bench-50.csv) · [`sdk-bench-50.json`](data/sdk-bench-50.json) · [`category-summary.csv`](data/category-summary.csv)  
**免费在线自测文档：** [ornitorank.me/tools/agent-docs-qa](https://ornitorank.me/tools/agent-docs-qa?utm_source=github&utm_medium=coding_agent_sdk_bench_zh)

---

## 分类汇总

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/sdk-category-readiness-dark.svg">
    <img src="assets/sdk-category-readiness-light.svg" width="960" alt="Coding-Agent SDK Docs Readiness by Category (Dec 2026)">
  </picture>
</p>

## 缺口与领先者对比

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/sdk-leaderboard-gaps-dark.svg">
    <img src="assets/sdk-leaderboard-gaps-light.svg" width="960" alt="API/SDK Agent DX Score: Lowest Gaps vs Leaders (Dec 2026)">
  </picture>
</p>

## 一键复现

```bash
pip install ornitorank httpx
python bench/run_sdk_docs_bench.py
python scripts/generate_charts.py
```

关联开源项目：[`emirflux/open-geo-benchmarks`](https://github.com/emirflux/open-geo-benchmarks) · [`emirflux/ornitorank`](https://github.com/emirflux/ornitorank) · [`emirflux/slimdom`](https://github.com/emirflux/slimdom) · [MIT License](LICENSE)
