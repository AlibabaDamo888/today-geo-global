# 7 天行动清单 · 外贸独立站 GEO（国外篇）

> 每天 30–60 分钟。有账号的步骤（GSC / Bing / Cloudflare）由站长本人做。

- **Day 0 · 体检**：`python3 scripts/check_crawlability.py 你的域名 --out report.md`。记下：严重几项、robots 拦了谁、WAF 拦了谁、原始 HTML 有没有 h1、有没有 sitemap/JSON-LD/hreflang。
- **Day 1 · 修严重项**：删掉 robots 里拦搜索类的规则；Cloudflare/WAF 放行搜索类 UA；去掉首页 noindex；把首页和商品页改成服务端输出正文（Shopify 用 Liquid 主题，WordPress 别用纯前端渲染）。
- **Day 2 · 放模板文件**：`robots.txt`（`templates/robots-ecommerce.txt` 或 `robots-allow-search.txt`）、`sitemap.xml`（Shopify 自带 / WordPress 自带，别重复建）、`llms.txt`（可选）、首页 `Organization` JSON-LD、商品页 `Product + Offer` JSON-LD、自指 canonical、多语言 hreflang（`templates/hreflang-snippet.html`）。
- **Day 3 · 官方提交**（站长本人）：Google Search Console 验证 + 提交 sitemap + URL 检查；Bing Webmaster Tools 验证 + 提交 sitemap（可开 IndexNow）；顺手看 Cloudflare 的 AI Crawl Control / Bots 设置。
- **Day 4 · 复测**：`bash templates/curl-selfcheck.sh https://你的域名/`；再跑 `check_crawlability.py 你的域名 --strict`，目标是严重项 = 0。
- **Day 5 · 首轮验收提问**：按 `templates/acceptance-questions.md` 4 问，在 ChatGPT（搜索）/ Perplexity / Claude / Copilot / Google AI 概览 各问一次，填记录表。
- **Day 6 · 内容补强**：把 4 问里竞品被引用的页面类型列出来；挑 1 个主推产品，补英文 FAQ / 对比段 / 选购指南。
- **Day 7 · 看日志 + 复盘**：CDN / 服务器日志按 UA 过滤，看有没有 `OAI-SearchBot`、`Claude-SearchBot`、`PerplexityBot`、`Googlebot`、`bingbot`、`Applebot` 的 200；区分「没抓到」还是「抓到没引用」，定下一周动作；之后每 1–2 周复测同组 4 问。
