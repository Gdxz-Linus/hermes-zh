---
name: blocked-page-recovery
description: "用于页面抓取被阻断后恢复其内容时：403/429、付费墙、WAF、机器人拦截。"
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [Research, Archives, Wayback, Paywall, WAF, Fallback]
    related_skills: [grounded-citations]
---

# 受阻页面恢复

当页面抓取不到时——403/429、Cloudflare 的「Just a moment...」、付费墙，
或机器人检测的过渡拦截页——不要放弃，也不要对同一个 URL 反复重试。
第三方服务常常持有该页面的**副本**。沿下面这条阶梯逐级下降，成本最低者优先。

## 阶梯

```
1. Wayback Machine  — archive.org "available" API  (snapshot + timestamp)
2. archive.today    — domain rotation: archive.ph → .md → .li → .is
3. Jina Reader      — only if JINA_API_KEY is set  (live server-side render)
4. API-first pivot  — look for /api/, /graphql, .json, or RSS on the same host
5. Real browser     — browser tool as the last, most expensive resort
```

用随附脚本一次运行即可：

```bash
python3 scripts/recover_page.py "https://example.com/blocked-article" --json
```

该脚本按顺序尝试每条路径，校验每个响应体（见下文「虚假成功」），并打印首个真实命中的结果及其来源出处。

## 出处纪律（不可协商）

每一份恢复的副本都带有一个出处，引用时你**必须**保留它：

| 路径 | 出处 | 引用方式 |
|-------|-----------|-------------|
| Wayback / archive.today | `snapshot` | 引用时**须附快照日期**：「as archived 2026-08-06」。绝不可把快照当作实时页面呈现——它可能已过期。 |
| Jina Reader | `live` | 对实时页面的服务端重新渲染；按常规引用。 |
| Live fetch / browser | `live` | 按常规引用。 |

如果用户需要*当前*数据（价格、库存、突发新闻），快照只是背景，而非答案——需明确说明这一点并注明其时间新旧。

## 手动路径

### 1. Wayback Machine（出处最佳，优先尝试）

```bash
# Discovery: returns closest snapshot URL + timestamp as JSON
curl -sL "https://archive.org/wayback/available?url={URL}"
# Then fetch archived_snapshots.closest.url
```

若要枚举大量快照（或恢复已删除页面），使用 CDX 索引：

```bash
curl -sL "https://web.archive.org/cdx/search/cdx?url={URL}&output=json&limit=10"
```

CDX 在高负载下会间歇性返回 503——若发生，回退到 `available` API，不要反复重试猛击它。

适用于：任何公开可爬取的 URL。不适用于：被 robots 屏蔽的站点、从未被爬取的 URL、纯 JS 的 SPA（快照不会渲染）。

### 2. archive.today（付费墙、已删除内容）

用户提交的存档——常收录 Wayback 所缺失的付费墙新闻文章。
它会激进限流（429）并轮换域名，因此需遍历：

```bash
for d in archive.ph archive.md archive.li archive.is; do
  curl -sL --max-time 20 "https://$d/newest/{URL}" -o ~/.hermes/cache/scratch/page.html \
    -w "%{http_code}" && break
done
```

**校验响应体，而非状态码**——429 仍会附带数 KB 的限流 HTML，仅凭大小检查会看起来像成功。

### 3. Jina Reader（需要 JINA_API_KEY）

`r.jina.ai` 会在服务端用真实浏览器重新渲染实时页面，并返回 markdown。
匿名访问已不可用（401 → Turnstile）；需要密钥：

```bash
curl -s -H "Authorization: Bearer $JINA_API_KEY" "https://r.jina.ai/{URL}"
```

可处理存档无法应对的 JS SPA。当该环境变量未设置时，完全跳过此路径。

### 4. API 优先转向

WAF 对 HTML 表面的保护远比对其背后的数据端点更激进。在一个站点上经历 2-3 次被拦截的尝试后，停止与 HTML 缠斗，转而查找：

- 页面 URL 的 `/api/...`、`/graphql` 或 `.json` 变体
- RSS/Atom 订阅源（`/feed`、`/rss`，或你确实恢复到的任何副本中的 `<link rel="alternate">`）
- 站点地图（`/sitemap.xml`），可揭示可能未被门禁的规范 URL

## 虚假成功 —— 会说谎的路径

以下路径返回 HTTP 200 和一个看似合理、实则并非该页面的响应体。脚本会自动拒绝它们；你手动操作时也应拒绝：

- **Google Cache 已停用**（自 2024 年中起）。`webcache.googleusercontent.com`
  返回 200 与数十 KB 内容，但那是带 JS 重定向的 Google 搜索过渡页，并非缓存。绝不使用它。
- **AMP 缓存**（`*.cdn.ampproject.org`）大多返回约 300 字节的
  `<title>Redirecting</title>` 元刷新存根，指回原始（被拦截的）URL。把它当作成功会造成抓取循环。
- **限流响应体**：archive.today 的 429 页面是数 KB 的 HTML。要检查目标页面的实际内容（标题词、预期字符串），而不只看大小。

脚本所采用的检测启发式：响应体低于每条路径的字节下限；元刷新/JS 重定向存根，且其目标为原始主机；过渡页标题（「Just a moment」「Redirecting」「Google Search」「Attention Required」）。

## 代理中继：不要使用

通用「网页代理」中继在构造上就是中间人。绝不通过它们发送 cookie 或 Authorization 请求头，也不要用它们获取用户会依赖的任何内容——出处无法核实。优先使用存档，至少它们会给自己的副本打上时间戳。
