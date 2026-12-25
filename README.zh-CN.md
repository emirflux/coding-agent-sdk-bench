[English](README.md) · **简体中文** · [交互式看板 (Pages)](https://emirflux.github.io/coding-agent-sdk-bench/) · [方法论](METHODOLOGY.md) · [原始验证证据](data/verification-evidence.md)

# Coding-Agent SDK Bench (`v2026.12.25`)

**开放可复现的基准测试：实测 50 个热门 API/SDK 文档的 Agent 可读性 HTTP 信号（Auth、数据库、支付、邮件、AI 基础设施）。**

> **范围说明：** 本测试衡量的是确定性的 **HTTP 可访问性与可读性信号**（`OrnitoBot/1.0`，`2026-12-25 UTC` 实时采集），**并未**实际运行 Claude Code、Cursor 或 Codex 执行编程任务，也不声称 Agent 一定会因这些分数切换 SDK。完整公式与采样限制见 [`METHODOLOGY.md`](METHODOLOGY.md)。

- **49 / 50 返回 HTTP `200` 可达**（**`0` 网络传输错误**，`1` 家 HTTP `403` WAF 拦截）：
  - **1 / 50（`Algolia`）** 对 `OrnitoBot/1.0` 返回 **HTTP `403` WAF 验证页**（不代表已验证的 OpenAI/Anthropic IP 被封禁）。
  - **1 / 49（`Convex`，74/100）** 纯 HTML 仅 3 个可见词，触发 **`JS_SHELL_RISK`**。
  - **11 / 49（`22.4%`）** 不支持 **`Accept: text/markdown`**：`Supabase`、`Appwrite`、`Prisma`、`PostHog`、`PayPal`、`Square`、`Adyen`、`Chargebee`、`Kinde`、`Descope`、`Lemon Squeezy`。
  - **3 / 49（`6.1%`）** 在 `/llms.txt` 最多 8 条采样链接中出现**真实异常（非 `405`）**：
    - `CockroachDB`（2× `404`：`/download/`、`/pricing.json`）
    - `Polar`（1× `404`：`/docs/package.json`）
    - `Square`（1× `503`：`/docs/build-basics/common-api-patterns/idempotency`）
  - **6 / 49（`12.2%`）** 的 `/llms.txt` 中包含 `GET` 返回 **`HTTP 405`** 的疑似 `POST`-only MCP 端点（`Clerk`、`Auth0`、`Better Auth`、`Resend`、`Twilio`、`OpenRouter`），**已排除死链扣分（0 扣分）**并记录在 [`data/verification-evidence.md`](data/verification-evidence.md)。
  - **18 家在 HTTP 启发式评分中拿到 100/100**（均分 **94.4**）；`Payments & Billing` 均分最低（**89.8**，`text/markdown` 仅 **50%**），`Email & Notifications` Markdown 覆盖率最高（**100%**）。

**数据下载：** [`sdk-bench-50.csv`](data/sdk-bench-50.csv) · [`sdk-bench-50.json`](data/sdk-bench-50.json) · [`category-summary.csv`](data/category-summary.csv) · [`verification-evidence.md`](data/verification-evidence.md)  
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
