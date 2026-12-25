# 中文社区发布工具包（V2EX · 掘金 · Linux.do · 知乎）

## 1. V2EX (`/go/share` 或 `/go/programmer`)
**标题：** `实测了 50 个热门 API/SDK 文档在 Claude Code 与 Cursor 下的可读性，发现 8 家 /llms.txt 有死链、11 家不支持 Markdown（附开源 CSV/JSON）`

**正文：**
```text
现在写代码越来越少自己翻文档了，都是直接让 Claude Code / Cursor / Codex 去读 Auth、DB、支付、邮件、AI Infra 文档并选型 SDK。

所以我们写了个公开可复现的脚本，实时测试了 50 个全球热门 API/SDK 文档：
https://github.com/emirflux/coding-agent-sdk-bench

实测发现（49/50 可达，0 造假数据）：
- 1 家（Algolia）直接返回 HTTP 403 WAF 拦截
- 1 家（Convex）纯 HTML 存在 JS-Shell 空壳风险
- 8 家 /llms.txt 内部存在死链（Auth0/CockroachDB/Twilio 各 2 条，Better Auth/Clerk/Polar/Resend/OpenRouter 各 1 条）
- 11 家仍不支持 Accept: text/markdown（Supabase、PostHog、Prisma、Appwrite、PayPal、Square、Adyen、Chargebee、Kinde、Descope、Lemon Squeezy）
- 14 家拿到 100/100（WorkOS、Turso、Neon、Creem、Resend 系 Loops/Plunk/Novu/Knock、Tavily、Exa、Firecrawl、Cloudflare、Vercel 等）

在线免费自测自己产品的文档：https://ornitorank.me/tools/agent-docs-qa
欢迎提 PR 补充你常用的 SDK 文档！
```

## 2. 掘金 (Juejin) / 知乎专栏
- **标题：** `实测 50 个全球热门 API 文档：AI 编程时代，你的文档正在被 Claude Code 和 Cursor 跳过吗？`
- **标签：** `AI`, `Claude Code`, `Cursor`, `MCP`, `开源`, `开发者工具`
