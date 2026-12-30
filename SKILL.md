---
name: today-geo-global
description: "外贸独立站 AI 搜索优化（GEO）· 国外篇：输入一个独立站域名就能体检——robots.txt 有没有拦 OAI-SearchBot、Claude-SearchBot、PerplexityBot、Googlebot、bingbot 等 AI 爬虫，Cloudflare/WAF 是否拦、页面是否正文直出、sitemap/JSON-LD/hreflang/llms.txt 是否齐全，输出中文报告与优化清单；附各厂商爬虫 UA 卡、robots/sitemap/JSON-LD 模板、7 天行动清单与验收话术。ChatGPT、Perplexity、Copilot、Google AI 概览搜不到自家独立站时用。"
metadata:
  version: "today.1"
  today:
    category: geo
    include_in_prompt: [interaction, execution]
allowed-tools: "Read, Bash"
---

# today-geo-global（外贸独立站 AI 搜索优化 · 国外篇）

面向**做外贸独立站的站长/运营**：让自家店铺被 ChatGPT、Google AI 概览、Perplexity、Copilot、Claude 搜到并引用。
数据截至 **2026-12-29**；一家一张卡见 `references/vendors.md`，来源与核实级别见 `references/sources.md`。国内 AI 用 `today-geo-cn`。

## 先看三句话

1. **输入域名就能体检**：`python3 scripts/check_crawlability.py yourstore.com --out report.md` —— 查 robots、用各家 AI UA 实抓首页/商品页、看正文是否直出、结构数据与 WAF，输出中文报告 + 按优先级排好的优化清单。
2. **只放行「搜索类」就能被引用**：`OAI-SearchBot`、`Claude-SearchBot`、`PerplexityBot`、`Amzn-SearchBot`、`Applebot`、`Googlebot`、`bingbot`。训练类（`GPTBot`、`ClaudeBot`、`Google-Extended`、`Applebot-Extended`、`CCBot`、`meta-externalagent`）单独开关，封了不影响搜索。
3. **没有任何「一键提交给 ChatGPT 收录」的入口**；能点按钮提交的只有 Google Search Console 与 Bing Webmaster Tools（+ IndexNow）。放行 + 页面可读 + 被传统搜索索引，才是 AI 能引用你的前提。

## 何时用 / 何时不用

- **用**：独立站上线后 / 改版后做 AI 可见性体检；「ChatGPT 搜不到我们店」「Perplexity 引的是竞品」；要写 robots.txt、sitemap、Product/Organization JSON-LD、hreflang、llms.txt。
- **用**：查某家国外 AI 的爬虫 UA、官方站长入口。
- **不用**：国内 AI（豆包、DeepSeek、元宝、文心、Kimi、通义、夸克）→ 用 `today-geo-cn`；买广告/付费收录/刷量 → 不做。

## 5 步流程：域名 → 体检 → 优化清单 → 修 → 验收

**第 1 步 · 拿域名**：问清站点（含 www 与否）、主语言/币种、平台（Shopify / WooCommerce / 自建 / 其它）、是否挂 Cloudflare。只有域名也能跑。

**第 2 步 · 跑体检**（30 秒–1 分钟；默认查国外爬虫、抽查 2 个内页）：

```bash
python3 scripts/check_crawlability.py yourstore.com --out report.md
```

可选：`--pages 3` 多抽内页；`--profile all` 国外+国内一起查；`--json` 要机器可读；`--strict` 有严重项时退出码 1。报告分 7 节：一句话结论、首屏基础、robots 判定、UA 实测、文件结构、内页抽查、需人工项、优化清单。

**第 3 步 · 读报告，先修「严重」**（脚本已分好级）：
- 首页打不开 / 首页 `noindex` / 原始 HTML 无 `<h1>`、正文 < 300 字符（JS 渲染）→ 先修这些，否则后面全白做；
- 搜索类 UA 被 robots 拦 → 删规则（模板 `templates/robots-allow-search.txt`，电商站用 `templates/robots-ecommerce.txt`）；
- 浏览器 UA 200 但 AI UA 403/429/503 → WAF/CDN 拦截，按 `references/platforms.md` 放行；
- 内页 `noindex` / 商品页没 Product JSON-LD / 无 sitemap / 无 canonical / 多语言无 hreflang → 「建议」级，套模板。

**第 4 步 · 套模板改站**（每项都给了可直接抄的文件）：

| 缺什么 | 抄哪个 | 改哪 |
|---|---|---|
| robots 放行 | `templates/robots-allow-search.txt`（最开放）/ `robots-block-training.txt`（禁训练）/ `robots-ecommerce.txt`（电商推荐） | 域名 |
| sitemap | `templates/sitemap.xml`、多语言用 `templates/sitemap-multilang.xml` | 域名、lastmod |
| 站点摘要给 AI | `templates/llms.txt`（可选，非标准） | 店名、主推品类、政策页 |
| 商品结构化数据 | `templates/jsonld-product-offer.json`（含多币种 `priceCurrency`） | 字段 |
| 品牌/站点 | `templates/jsonld-organization.json` | 品牌、logo、sameAs |
| 多语言 | `templates/hreflang-snippet.html` | 语言-URL 对照 |
| 提交入口 | Google Search Console、Bing Webmaster Tools（+ IndexNow） | 用账号（站长本人） |
| 快速复测 | `bash templates/curl-selfcheck.sh https://yourstore.com/` | — |

**第 5 步 · 验收**（7 天后，按 `templates/acceptance-questions.md`）：用固定 4 问在 ChatGPT（开搜索）/ Perplexity / Claude / Copilot / Google AI 概览 各问一次；记「有没有提到我、引了哪个 URL」。每 1–2 周同组复测。收益证据只认三种：①回答里出现你的 URL/品牌；②日志里出现这些 UA 的 200 请求；③GA4 来源含 chatgpt.com / perplexity.ai / claude.ai / copilot.microsoft.com。

## 体检项与判定（脚本做什么 / 人工做什么）

| 体检项 | 脚本自动 | 判定 |
|---|---|---|
| robots.txt 是否拦各 AI UA | ✅ 解析并逐 token 判定（最长匹配规则） | 搜索类被拦 = 严重 |
| Cloudflare / WAF 拦截 | ✅ 浏览器 UA 与各 AI UA 对比 + cf-ray/挑战页识别 | 浏览器 200 而 AI UA 4xx = 严重 |
| HTTP 直出正文（首页 + 商品/分类页） | ✅ 各 AI UA 实抓，看 h1 / 正文文本 / JSON-LD | 无 h1 或正文 < 300 = 严重（JS 渲染） |
| sitemap / llms.txt / robots Sitemap | ✅ 试 `/sitemap.xml`、`/sitemap_index.xml`、`/wp-sitemap.xml`、robots 里指的文件 | 无 sitemap = 建议 |
| JSON-LD（Organization/Product/Offer） | ✅ 解析 @type | 首页无 Organization/WebSite = 建议；商品页无 Product = 建议 |
| canonical / meta robots / hreflang | ✅ 读首页与内页标签；hreflang 看数量、自指、x-default | 缺 = 建议/可选 |
| TTFB / JS 依赖 | ✅ 记 TTFB；原始 HTML 文本量判断是否靠 JS 渲染 | TTFB > 1.5s = 建议 |
| 是否被 Google / Bing 索引 | ❌ 需人工（搜索页反爬，结果不可靠） | 搜 `site:域名`，或 GSC / Bing 网址检查 |
| 官方站长提交 | ❌ 需站长本人账号 | 见「官方入口」 |
| AI 提问验收 | ❌ 需人工 | `templates/acceptance-questions.md` |
| 服务器日志有无 AI UA | ❌ 需人工（CDN/主机后台按 UA 过滤） | 上线 7 天后看 |

## 国外厂商速查（完整卡片见 `references/vendors.md`）

| 厂商 / 产品 | 搜索/引用类（要放行） | 训练类（可单独封） | 用户触发（robots 拦不住） | 官方入口 |
|---|---|---|---|---|
| OpenAI / ChatGPT | `OAI-SearchBot` | `GPTBot` | `ChatGPT-User` | 无站长入口（文档 platform.openai.com/docs/bots） |
| Google / Gemini、AI 概览 | `Googlebot` | `Google-Extended`（控制 token，不影响搜索） | — | Google Search Console |
| Anthropic / Claude | `Claude-SearchBot` | `ClaudeBot` | `Claude-User` | 无 |
| Microsoft / Bing、Copilot | `bingbot` | —（`adidxbot`、`BingPreview` 同族） | — | Bing Webmaster Tools；IndexNow |
| Perplexity | `PerplexityBot` | —（官方称不用于训练） | `Perplexity-User`（不遵守 robots） | 无 |
| Apple / Siri、Spotlight | `Applebot` | `Applebot-Extended` | — | 无（applebot@apple.com） |
| Amazon / Alexa+、Rufus | `Amzn-SearchBot` | `Amazonbot` | `Amzn-User` | 无（amazonbot@amazon.com） |
| Meta AI | — | `Meta-ExternalAgent` | `facebookexternalhit`（链接预览） | 无（webmasters@meta.com） |
| Common Crawl | — | `CCBot` | — | 无 |

未核实：Mistral `MistralAI-User`、xAI Grok、Cohere、`DuckAssistBot`、Yandex —— 都标「未核实」，别写死。

## 外贸独立站场景要点（详见 `references/platforms.md`）

- **多语言**：每个语言版本互指 hreflang + 自身 + `x-default`；用子目录（`/fr/`）或子域都行，但 hreflang 要一一对应并可在 sitemap 里用 `xhtml:link` 再标一次。
- **多币种**：商品 JSON-LD 的 `Offer.priceCurrency` 写页面实际展示币种；多币种展示页只保留一个 canonical，别让 `/en-us/`、`/en-gb/` 互相重复。
- **Shopify**：自动生成 `/robots.txt`（已屏蔽 `/checkout`、`/cart`、`/account`、`/orders` 等）；要加规则改主题代码里的 `robots.txt.liquid`（第三方教程口径，未直读官方）；主题是 Liquid 服务端输出，正文一般直出；`/sitemap.xml` 自带（索引型）。
- **WooCommerce / WordPress**：WP 5.5+ 未放物理文件时虚拟输出 robots（`Disallow: /wp-admin/`、`Allow: /wp-admin/admin-ajax.php`、`Sitemap: /wp-sitemap.xml`）；WooCommerce 默认给 cart / checkout / my-account 加 `noindex`（不要为了「收录」把它去掉）；过滤/排序/`?s=` 参数页用 robots 屏蔽。
- **Cloudflare / WAF**：最常见「浏览器能开、AI 爬虫 403」。在 Security → Bots / AI Crawl Control 里放行搜索类（官方称默认策略会拦混合用途 AI 爬虫，细节为二手）；不要开「阻止所有机器人」。
- **JS 渲染**：Headless / SPA 主题先看 `curl` 拿到的 HTML 有没有正文；没有就上 SSR/预渲染（Shopify 用 Liquid 主题，WordPress 别用纯前端渲染）。
- **地域限制**：只允许目标国访问会挡住海外/国内的 AI 爬虫 IP，先把抓取 IP 放行。
- **内容**：把「材质、尺码、物流、退换、FAQ」写成文字，别只放图片；英文内容为主时，页面标题写「产品词 + 卖点 + 品牌」。

## 7 天行动清单

- **Day 0**：`python3 scripts/check_crawlability.py 域名 --out report.md`，把「严重」项列出来（截个图/存报告）。
- **Day 1**：修严重项——删 robots 里的 AI 拦截 / WAF 放行搜索类 / 修 noindex / 让首页与商品页正文直出。
- **Day 2**：放 `robots.txt`（按模板）、`sitemap.xml`、`llms.txt`、首页 Organization + 商品页 Product JSON-LD、canonical、hreflang。
- **Day 3**：Google Search Console + Bing Webmaster Tools 验证站点、提交 sitemap；Bing 可开 IndexNow。**（需站长本人账号）**
- **Day 4**：`bash templates/curl-selfcheck.sh https://yourstore.com/` 复测；再跑一遍 `check_crawlability.py --strict` 确认严重项 = 0。
- **Day 5**：首轮 AI 提问验收（4 问），填记录表。
- **Day 7**：看服务器/CDN 日志有没有 `OAI-SearchBot`、`Claude-SearchBot`、`PerplexityBot`、`Googlebot`、`bingbot`、`Applebot` 的 200 请求；没引用 → 先分清是「没抓到」还是「抓到没引用」，再看内容/关键词，别急着大改。

## 验收话术（4 问，详见 `templates/acceptance-questions.md`）

1. What are the best [product category] brands for [use case]?（看有没有提到你的品牌）
2. Where can I buy [你的主推产品] online and ship to [目标国家]?
3. Is [你的品牌名] legit? What do reviews say about [品牌]?
4. [你的品牌名] vs [竞品] — which is better for [场景]?

## 和别的技能配合

- `today-geo-cn`：国内 AI（豆包、DeepSeek、元宝、文心、Kimi、通义、夸克）的索引来源、站长入口与体检；`--profile all` 一次查两边。
- 核实口径（只认一手来源、二手标「第三方称」）来自 `project/x-verification-playbook.md`。
- 早前国内方案报告 `storage://user/国内AI收录与推广方案-2026-12-29.md` 可作参考（其中「讯飞星火」一处笔误已在 cn 技能纠正为腾讯混元）。

## 规则

- **不编造**：UA、入口、政策都带来源与查询日 2026-12-29；查不到标「未核实」，并写清在哪没查到。
- 来源三级：官方直读 > 官方镜像 > 二手；引用时照抄级别。
- 不承诺「放行就一定被引用」：收录是概率 + 周期，验收看证据。
- 脚本只读公开页面，不登录、不发帖、不提交表单；要账号的操作（GSC、Bing、WAF 后台）列给站长本人做。

## 文件地图

- `references/vendors.md` — 国外 10 张厂商卡（UA、用途、robots、独立站怎么做、入口、核实）
- `references/platforms.md` — Shopify / WooCommerce / WordPress / Cloudflare 等平台设置与常见坑
- `references/sources.md` — 来源编号、日期、核实级别
- `references/github-robots-2026-12-29.md` — github.com 当日 robots 摘录（内容放 GitHub 时参考）
- `templates/` — robots 三套、sitemap（单语/多语言）、llms.txt、JSON-LD（Product/Organization）、hreflang、curl 自检、验收提问、7 天清单、示例报告
- `scripts/check_crawlability.py` — 体检脚本（输入域名 → 中文报告）
- `README.md` / `NOTICE.md` / `LICENSE`
