# 中文社区发布工具包（V2EX · 掘金 · Linux.do · 知乎）

## 1. V2EX (`/go/share` 或 `/go/programmer`)
**标题：** `实测了 50 个热门 API/SDK 文档的 Agent 可读性 HTTP 信号：11 家不支持 Markdown、3 家 /llms.txt 采样有死链（附原始 HTTP 证据）`

**正文：**
```text
最近做了一个开放可复现的基准测试，专门衡量 50 个热门 API/SDK 文档（Auth、数据库、支付、邮件、AI 基础设施）的确定性 HTTP 可读性信号（注意：不代表实测 Claude Code / Cursor 编程任务成功率）：
https://github.com/emirflux/coding-agent-sdk-bench

实测数据（2026-12-25 UTC，OrnitoBot/1.0，49/50 返回 200，0 传输错误）：
- 1 家（Algolia）返回 HTTP 403 WAF 验证页
- 1 家（Convex，74/100）纯 HTML 仅 3 个可见词（JS_SHELL_RISK）
- 11 家（22.4%）不支持 Accept: text/markdown（Supabase、PostHog、Prisma、Appwrite、PayPal、Square、Adyen、Chargebee、Kinde、Descope、Lemon Squeezy）
- 3 家在 /llms.txt 最多 8 条采样链接中存在非 405 异常：CockroachDB（2× 404）、Polar（1× 404）、Square（1× 503）
- 踩坑修正：之前脚本把 6 家（Clerk、Auth0、Better Auth、Resend、Twilio、OpenRouter）的 MCP 端点 GET 返回 HTTP 405 误判成了死链，已单独归档且 0 扣分
- 18 家在 HTTP 启发式评分中达到 100/100（均分 94.4）

完整公式与采样限制见 METHODOLOGY.md，原始证据见 data/verification-evidence.md。
在线免费自测自己产品的文档：https://ornitorank.me/tools/agent-docs-qa
```

## 2. 掘金 (Juejin) / 知乎专栏
- **标题：** `实测 50 个全球热门 API 文档的 Agent 可读性 HTTP 信号（含误判 HTTP 405 的踩坑复盘）`
- **标签：** `AI`, `Claude Code`, `Cursor`, `MCP`, `开源`, `开发者工具`
