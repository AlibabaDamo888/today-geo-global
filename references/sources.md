# 来源清单与核实级别（查询日期 2026-12-29）

级别：**A 官方直读**（页面 200 且读到正文）· **B 官方镜像**（官方页 403/JS，经镜像或官方转述核对）· **C 二手**（第三方文章，仅作线索）· **U 未核实**

| 编号 | 来源 | 支撑的结论 | 页面日期 | 级别 |
|---|---|---|---|---|
| S1 | OpenAI 官方文档 platform.openai.com/docs/bots（curl 403，JS 渲染；openai.com/gptbot 308 跳此页） | 有官方爬虫文档页 | — | 官方页存在 |
| S2 | 官方文档镜像 https://m.w3cschool.cn/openai_api/openai_api-docs-bots.html | 四个爬虫（OAI-SearchBot、OAI-AdsBot、GPTBot、ChatGPT-User）及用途；约 24h 生效 | 2026 | B |
| S3 | Google 官方「常见抓取器」developers.google.cn 中文页 | Googlebot 说明、Google-Extended 为控制 token 不影响搜索 | 2026-12-08 | A |
| S4 | Google「generative AI controls」developers.google.cn 中文页 | Googlebot 与 AI 概览/AI 模式/Gemini 关系；Search Console 设置；robots meta | 页面末更 2026-12-10 | A |
| S5 | Anthropic 支持文章 https://support.anthropic.com/en/articles/8896518-... | ClaudeBot/Claude-User/Claude-SearchBot；robots 点名优先于 aipref | 2026-11-05 | A |
| S6 | Apple 支持 https://support.apple.com/en-us/119829 | Applebot / Applebot-Extended；applebot@apple.com | 2026-09-04 | A |
| S7 | Bing 官网 crawl 文档（Bing crawlers） | bingbot/adidxbot/BingPreview；robots 控速、Verify Bingbot | — | A |
| S8 | Perplexity 官方文档 https://docs.perplexity.ai/guides/bots（直连超时） | PerplexityBot 用途与 UA、IP 池 | — | 官方页存在 |
| S9 | Perplexity 官方文档镜像 https://axzhxmfygl.apifox.cn/doc-3393986 | PerplexityBot 完整 UA、Disallow 写法、IP 段 | 2026-09-08 | B |
| S10 | https://www.guangsuan.com/post/perplexity-citation-sources-buildout/ 与 pdflibr 爬虫库 | PerplexityBot 非训练、Perplexity-User 用户触发且不遵守 robots | 2026-09-18 | C |
| S11 | Meta 官方爬虫页（developers.facebook.com 文档） | facebookexternalhit / facebookcatalog / meta-externalagent；robots 写法；webmasters@meta.com；AS32934 | — | A |
| S12 | Amazon 官方 Amazonbot 页 | Amazonbot/Amzn-SearchBot/Amzn-User；不支持 crawl-delay；IP JSON；amazonbot@amazon.com；+1% 佣金 | 页面末更 2026-12-14 | A |
| S13 | Common Crawl 官方 FAQ | CCBot、遵循 nofollow | — | A |
| S14 | Bing Webmaster Tools https://www.bing.com/webmasters ；IndexNow https://www.indexnow.org | 官方提交入口 | — | A（页面 200/302） |
| S15 | GitHub 实时 robots.txt（https://github.com/robots.txt，存 /tmp/gh_robots.txt） | 各 AI token 在 github.com 的分组与放禁 | 抓取于 2026-12-29 | 一手实测 |
| S16 | Cloudflare AI Crawl Control 产品页 https://www.cloudflare.com/ai-crawl-control/ | 产品存在 | — | A（产品页）；策略细节为二手 |
| S17 | llmstxt.org；百度百科「LLMs.txt」条目（2026-10-21） | llms.txt 是提议草案、非 W3C 标准；Google 不用、Anthropic/Perplexity 有采用说法 | 2026 | 规范站 A；采用情况 C |
| S18 | Bing Webmaster 博客 2026-04（AI Performance 报告）通过搜索结果拿到 | Bing 站长后台 AI 报告 | 2026-04 | C（未直读官方） |
| S19 | IndexNow.org 文档 / Google 弃用 sitemap ping 的说明 | 推送与提交机制 | 2025–2026 | C 待复核 |

## 平台类（2026-12-29 改版新增，详见 references/platforms.md）

| S20 | allbirds.com 实时 robots.txt + HTML | Shopify 默认 robots、sitemap、正文直出、hreflang、ProductGroup | 抓取于 2026-12-29 | 一手实测 |
| S21 | Shopify robots.txt.liquid 教程（volcengine 2026-09-26 等） | 主题 robots.txt.liquid 可改 | 2025–2026 | C |
| S22 | WordPress 默认 robots / wp-sitemap 教程（seo628 2026-11 等） | WP 5.5+ 虚拟 robots 与 sitemap | 2026 | C |
| S23 | WooCommerce noindex 实现（guangsuan 2026-09-26 等） | cart/checkout/my-account 默认 noindex | 2026 | C |
| S24 | Cloudflare AI Crawl Control | 默认拦混合用途 AI 爬虫 | — | A/C |

## 本轮没取到全文的
- platform.openai.com/docs/bots（403）；docs.perplexity.ai（超时）；developers.google.com 直连（用 .cn 成功）；kimi.com 官方爬虫页在 CN 篇已直读成功。

## 一句话口径
- 「官方直读」才敢写「官方写明」；「官方镜像」写「官方文档（镜像核对）」；「二手」一律写「第三方称」；查不到写「未核实」。
