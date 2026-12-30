# 参考：github.com/robots.txt 关键摘录（2026-12-29 抓取）

> 什么时候用得上：独立站通常不靠 GitHub；但如果你的产品文档、资料下载、图片或小型落地页托管在 GitHub（仓库页 / GitHub Pages），国外 AI 能不能读就取决于这份规则。

抓取方式：`curl -sL https://github.com/robots.txt`（30,190 字节，抓于 2026-12-29）。该文件只管 `github.com`，**不管 `github.io`**（GitHub Pages 站点的 robots.txt 由该站点自己放）。

## 分组摘要

| 规则组（User-agent） | 关键内容 |
|---|---|
| `GPTBot`、`OAI-SearchBot`、`ChatGPT-User`、`ClaudeBot`、`Claude-SearchBot`、`Claude-User`、`PerplexityBot`、`Perplexity-User`（同一组） | `Crawl-delay: 1`；若干 `Allow:` 路径；`Disallow:` `/account-login`、`/copilot/`、`/search`、`/search/advanced`、`/gist/` 等 |
| `bingbot`、`adidxbot`、`BingPreview` | `Disallow:` `/account-login`、`*/tarball/`、`*/zipball/`、`/copilot/` 等；其余放行 |
| `AdsBot-Google`、`AdsBot-Google-Mobile` | 与上类似，主要禁账号/广告相关路径 |
| `Bytespider` | `Disallow: /`（**全站禁止**） |
| `baidu` | 只有 `crawl-delay: 1`（未封百度） |
| `*`（通配，覆盖 Googlebot、Applebot、Amazonbot、CCBot、Meta、KimiBot、搜狗、神马、360 等未单列的爬虫） | 若干 Allow；`Disallow:` `/account-login`、`/copilot/`、`/search`、`/gist/`、`/*?q=*` 等；**没有**全站 `Disallow: /` |
| Sitemap 行 | `Sitemap: https://github.com/sitemap_marketing.xml` |

## 对「页面放在 GitHub 上」的含义

1. **github.com 上的仓库页**：OpenAI / Claude / Perplexity 组可抓（限速 1 秒）；bingbot 可抓；Googlebot 走 `*` 组可抓；ByteDance Bytespider 全禁；百度可抓（限速）。
2. **想要国内豆包（Bytespider）也能读**：只能走 `github.io` 或你自己的域名（github.io 的 robots 不受 github.com 规则约束）；详见 `today-geo-cn`。
3. **独立站主体**：不要把商品页/结账放 GitHub——用自家域名 + 自建/Shopify，robots 自己掌控。
