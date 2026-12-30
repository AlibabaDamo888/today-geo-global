# 外贸独立站 · 常见平台设置与坑（国外篇）

核实级别同 `sources.md`：**A 官方直读** · **B 官方镜像** · **C 二手**（第三方教程，多个来源一致但未读官方） · **U 未核实**。
平台行为随版本变化，最终以你站点 `https://域名/robots.txt` 的实时返回和 `check_crawlability.py` 的实测为准。

---

## 1. Shopify

| 项 | 说明 | 核实 |
|---|---|---|
| robots.txt | 自动生成 `https://域名/robots.txt`，默认屏蔽 `/cart/`、`/checkout`、`/checkouts/`、`/orders`、`/account`、`/search`、`/collections/*sort_by*`、`/*?filter*` 等；要加/改规则编辑主题代码里的 `robots.txt.liquid` | 默认规则 = 2026-12-29 实测 allbirds.com（Shopify 站）；`robots.txt.liquid` 可改 = C（多篇 2025–2026 教程） |
| sitemap | 自带 `/sitemap.xml`（索引型，含 products / collections / pages / blogs 子 sitemap），不用手做 | 2026-12-29 实测 allbirds.com |
| 正文直出 | 主题是 Liquid 服务端输出，首页原始 HTML 直接含正文（allbirds 首页约 10 万字符文本、72 个 script） | 实测 |
| 多语言 / 多币种 | Shopify Markets 会自动输出 hreflang（含 x-default），可用国别子域（.co.uk / .com.au …） | 实测 allbirds 86 条 hreflang |
| 商品 JSON-LD | 主题输出 `ProductGroup` / `Product` JSON-LD；首页不一定有 `Organization`/`WebSite` | 实测（商品页 ProductGroup，首页无 JSON-LD） |
| 常见坑 | ① robots.txt 被某个 App 塞了 `Disallow: /` → 所有 AI 全挂，体检会先报 `*` 组；② 装「AI blocker」类 App（按 UA 拦 AI）→ 浏览器 200、AI UA 403；③ 密码页/密码保护的店（Online Store 有密码）AI 抓不到 | — |

## 2. WooCommerce / WordPress

| 项 | 说明 | 核实 |
|---|---|---|
| robots.txt | WordPress 5.5+ 在根目录没有物理文件时**虚拟输出**：`User-agent: *` / `Disallow: /wp-admin/` / `Allow: /wp-admin/admin-ajax.php` / `Sitemap: https://域名/wp-sitemap.xml`。放了物理 `robots.txt` 会**覆盖**虚拟输出 → `Sitemap:` 行必须自己写 | C（多篇 WP 教程口径一致） |
| sitemap | `/wp-sitemap.xml`（WP 5.5+ 自带）；用 Yoast / Rank Math 时分别是 `/sitemap_index.xml` | C |
| WooCommerce 交易页 | 默认给 cart / checkout / my-account 加 `noindex`（`wc_page_no_robots` → WP `wp_robots_no_robots`）。这是对的，不要为了「被收录」把 noindex 去掉 | C（第三方引官方代码参考，未在本人站点实测） |
| 应屏蔽的低价值页 | `?s=` 站内搜索、`?add-to-cart=`、`?filter_` / `?orderby=` 筛选排序、`/wp-json/`（可选项） | C |
| 常见坑 | ① SEO 插件把全站 `noindex`（上线时从 staging 带过来）→ 体检报首页 noindex；② 页面构建器只输出空壳、正文靠 JS 拼 → curl 看不到 h1/文本；③ 缓存插件把 `Vary: User-Agent` 搞坏 → 缓存了错误版本（少见） | — |

## 3. 自建站 / SPA（Next.js / Nuxt / React / Vue 等）

- **要 SSR / SSG**：`curl -A "OAI-SearchBot"` 拿到的 HTML 必须含 `<h1>` 与正文文本（体检看 `text_len`，< 300 判 JS 渲染 = 严重）。
- 纯 CSR（`<div id="root"></div>`）→ 上 SSR、静态导出或预渲染（prerender）。
- 用 SSR 时注意：`robots.txt`、`sitemap.xml` 要做成可路由的真实文件；`/llms.txt` 同理。
- 反代/CDN 不要按 UA 做「无头浏览器也没法过」的校验（JS 挑战页）——AI 爬虫不执行 JS 挑战。

## 4. Cloudflare / WAF（「浏览器能开、AI 爬虫 403」的头号原因）

- **先识别**：响应头有 `cf-ray` / `server: cloudflare`，或 `cf-mitigated: challenge`，或页面是 `Just a moment...` / `Attention Required!` → 就是 Cloudflare 在做拦截或挑战。体检报告「WAF/CDN 线索」一栏会写。
- **Cloudflare 的几层开关**：Security → Bots（Bot Fight Mode / Super Bot Fight Mode，可按「已验证机器人 / 疑似机器人」分别设）、AI Crawl Control（按爬虫类别放行/拦截）、WAF 自定义规则（按 UA 或 IP 拦）、Turnstile/Managed Challenge 规则。
- **官方口径**：Cloudflare 自 2025 年起默认拦截「混合用途（训练+Agent）」的 AI 爬虫，搜索类默认放行；具体默认名单会变 → **C 二手**（Cloudflare 博客/产品页未逐条直读），以你后台 Security → Events 的实时记录为准。
- **排查步骤**：① Security → Events，筛选 User-Agent 含 `OAI-SearchBot` / `ClaudeBot` / `PerplexityBot` `Googlebot`（看是 Block 还是 Challenge）；② 有 Block → 对应规则放行或加 Skip；③ Bot Fight Mode 开着且拦了「verified bots」→ 改为放行已验证机器人 / 关闭；④ 改完用 `bash templates/curl-selfcheck.sh` 复测。
- 其它 WAF：Sucuri（`x-sucuri-id`）、Imperva（`incap_ses` cookie）、Akamai、AWS WAF / CloudFront 函数，逻辑一样：按 UA 或 IP 放行搜索类 AI。

## 5. 多语言（hreflang）

- 每个语言版本互指一组 + 含自身 + `x-default` 指向默认版；`hreflang="en-GB"` 这种带地区的写法用于区分同语言不同市场（如 /en-us/ 与 /en-gb/）。
- 写法两处任选其一或都做：页面 `<head>` 的 `<link rel="alternate" hreflang>`（`templates/hreflang-snippet.html`）、sitemap 里的 `xhtml:link`（`templates/sitemap-multilang.xml`）。
- 常见错：只在首页放 hreflang、子页面不放；把 `x-default` 漏了；不同语言版本用同一 canonical（应该各自自指）。
- Google 官方多语言指南：developers.google.cn/search/docs/specialty/international/localized-versions（A，往轮已直读同域页面）。

## 6. 多币种

- 产品 `Offer.priceCurrency` 写该页面实际展示币种（USD/EUR/GBP/AUD/CNY…），价格与页面一致；车/结账页不索引，不影响。
- 同语言多币种（一个页面切换币种）→ 一个 canonical，别让币种参数生成重复页；多国子域/子目录 → 用 hreflang 区分市场。
- 别在 JSON-LD 里写错币种（常见：页面是 USD，schema 写 CNY → 富媒体结果价格不符）。

## 7. 常见误操作（体检里会直接标「严重」）

| 误操作 | 后果 |
|---|---|
| `User-agent: *` 下 `Disallow: /` | 所有未单列的 AI/搜索爬虫全被拦 |
| robots 里写 `Disallow: /` 又指望 AI 搜到你 | 矛盾，先删 |
| 用 robots 封 `Googlebot` 或 `bingbot` | 从搜索里消失，AI 概览/Copilot 也没得引 |
| 屏蔽 CSS/JS 目录（`/_next/`、`/wp-content/`） | 渲染与移动端评分受影响（训练类可封，搜索类别封） |
| 用 robots 挡用户触发类（`ChatGPT-User` 等） | 不一定听，要挡用 WAF |
| 把 `noindex` 当隐私保护 | 只是不让进索引，抓取与展示仍可能；交易/账户页靠登录保护 |

---

## 来源（平台类，2026-12-29 查询）

| 编号 | 来源 | 支撑 | 级别 |
|---|---|---|---|
| S20 | allbirds.com 实时 robots.txt + HTML（2026-12-29 抓取） | Shopify 默认 robots 规则、sitemap 索引型、正文直出、hreflang 数量、商品页 ProductGroup | 一手实测 |
| S21 | Shopify robots.txt 修改教程（volcengine 2026-09-26；10100 2025-12-25；uweb 2025-06-05） | `robots.txt.liquid` 可改、默认规则 | C 二手 |
| S22 | WordPress robots 虚拟输出与 `/wp-sitemap.xml`（seo628 2026-11；wordpressx 2026-10） | WP 5.5+ 默认 robots 三行 + sitemap；物理文件覆盖虚拟输出 | C 二手 |
| S23 | WooCommerce noindex 实现（guangsuan 2026-09-26；volcengine 2026-12-20） | `wc_page_no_robots` → `wp_robots_no_robots`，cart/checkout/my-account 默认 noindex | C 二手（引官方代码参考） |
| S24 | Cloudflare AI Crawl Control 产品页（往轮直读）；默认策略 | Cloudflare 默认拦混合用途 AI 爬虫 | A（产品存在）/ C（默认策略细节） |
