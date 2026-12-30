# 示例体检报告 · https://www.allbirds.com（Shopify + Cloudflare 真实抓取，2026-12-29，国外篇默认档）

- 抓取时间：2026-12-29 08:22:30 +0000　检查档位：global　工具：today-geo 系列 `check_crawlability.py`
- 结论：**严重 0 项** · 建议 3 项 · 可选 0 项 · 通过/信息 6 项

## 0. 一句话结论

基础可抓性没问题：AI 爬虫能拿到原始 HTML。接下来看「建议」项做加分，然后做人工项（索引检查 + AI 提问验收）。

## 1. 基础可达性与首屏

| 检查 | 结果 |
|---|---|
| 首页状态（浏览器 UA） | 200 |
| TTFB（首字节） | 1.02 s |
| HTML 大小 | 743 KB |
| Server / CDN | cloudflare（cf-ray 存在，走 Cloudflare） |
| 技术栈线索 | cloudflare |
| `<html lang>` | en-US |
| `<title>` | Allbirds: Comfortable, Sustainable Shoes & Apparel |
| `<h1>` | Gifts they'll actually wear. |
| 原始 HTML 正文文本量 | 100422 字符；script 72 个；正文直出 OK |
| meta robots | 无（默认可索引） |
| canonical | https://www.allbirds.com/ |
| hreflang | 86 条；x-default 有 |
| 首页 JSON-LD 类型 | 无 |
| Open Graph 标签 | 9 个 |

## 2. robots.txt

- 状态：200　分组：2　Sitemap：https://www.allbirds.com/sitemap.xml

| 爬虫 UA token | 厂商/产品 | 类型 | robots 判定（根路径 /） | 依据 |
|---|---|---|---|---|
| `OAI-SearchBot` | OpenAI / ChatGPT 搜索 | 搜索/引用 | ✅ 放行 | * 组 /（未单列，走通配） |
| `ChatGPT-User` | OpenAI / 用户发起的访问 | 用户触发 | ✅ 放行 | * 组 /（未单列，走通配） |
| `GPTBot` | OpenAI / 训练 | 训练 | ✅ 放行 | * 组 /（未单列，走通配） |
| `Googlebot` | Google 搜索（含 AI 概览） | 搜索/引用 | ✅ 放行 | * 组 /（未单列，走通配） |
| `bingbot` | Bing 搜索 / Copilot 检索 | 搜索/引用 | ✅ 放行 | * 组 /（未单列，走通配） |
| `Claude-SearchBot` | Anthropic / Claude 搜索 | 搜索/引用 | ✅ 放行 | * 组 /（未单列，走通配） |
| `Claude-User` | Anthropic / 用户发起 | 用户触发 | ✅ 放行 | * 组 /（未单列，走通配） |
| `ClaudeBot` | Anthropic / 训练 | 训练 | ✅ 放行 | * 组 /（未单列，走通配） |
| `PerplexityBot` | Perplexity 搜索引用 | 搜索/引用 | ✅ 放行 | * 组 /（未单列，走通配） |
| `Perplexity-User` | Perplexity / 用户发起 | 用户触发 | ✅ 放行 | * 组 /（未单列，走通配） |
| `Applebot` | Apple / Siri、Spotlight | 搜索/引用 | ✅ 放行 | * 组 /（未单列，走通配） |
| `Amazonbot` | Amazon / Alexa+、Rufus | 训练 | ✅ 放行 | * 组 /（未单列，走通配） |
| `Amzn-SearchBot` | Amazon 搜索 | 搜索/引用 | ✅ 放行 | * 组 /（未单列，走通配） |
| `Meta-ExternalAgent` | Meta AI | 训练 | ✅ 放行 | * 组 /（未单列，走通配） |
| `CCBot` | Common Crawl 公共语料 | 训练 | ✅ 放行 | * 组 /（未单列，走通配） |
| `Google-Extended` | Google-Extended | 控制 token | —（只认 token，不看路径） | AI 训练开关：写在 robots 里即生效 |
| `Applebot-Extended` | Applebot-Extended | 控制 token | —（只认 token，不看路径） | AI 训练开关：写在 robots 里即生效 |
| `OAI-AdsBot` | OAI-AdsBot | 控制 token | —（只认 token，不看路径） | OpenAI 广告/商业用途 |

> 说明：训练类被拦不算错；搜索/引用类被拦 = 对应 AI 很难引用你。用户触发类 robots 不保证拦得住，要挡只能在 WAF。

## 3. AI 爬虫 UA 实测（拉首页）

| UA token | 类型 | HTTP | TTFB | 字节 | title | h1 | 正文文本 | JSON-LD 类型数 | 判定 |
|---|---|---|---|---|---|---|---|---|---|
| `OAI-SearchBot` | 搜索/引用 | 200 | 1.02s | 758302 | 有 | 1 | 100222 | 0 | ✅ 能拿到 |
| `ChatGPT-User` | 用户触发 | 200 | 0.91s | 758302 | 有 | 1 | 100222 | 0 | ✅ 能拿到 |
| `GPTBot` | 训练 | 200 | 0.94s | 758302 | 有 | 1 | 100222 | 0 | ✅ 能拿到 |
| `Googlebot` | 搜索/引用 | 200 | 0.93s | 758302 | 有 | 1 | 100222 | 0 | ✅ 能拿到 |
| `bingbot` | 搜索/引用 | 200 | 0.91s | 758302 | 有 | 1 | 100222 | 0 | ✅ 能拿到 |
| `Claude-SearchBot` | 搜索/引用 | 200 | 0.91s | 758302 | 有 | 1 | 100222 | 0 | ✅ 能拿到 |
| `Claude-User` | 用户触发 | 200 | 0.96s | 758302 | 有 | 1 | 100222 | 0 | ✅ 能拿到 |
| `ClaudeBot` | 训练 | 200 | 0.97s | 758302 | 有 | 1 | 100222 | 0 | ✅ 能拿到 |
| `PerplexityBot` | 搜索/引用 | 200 | 0.95s | 758302 | 有 | 1 | 100222 | 0 | ✅ 能拿到 |
| `Perplexity-User` | 用户触发 | 200 | 1.07s | 758302 | 有 | 1 | 100222 | 0 | ✅ 能拿到 |
| `Applebot` | 搜索/引用 | 200 | 1.03s | 758302 | 有 | 1 | 100222 | 0 | ✅ 能拿到 |
| `Amazonbot` | 训练 | 200 | 0.89s | 761303 | 有 | 1 | 100422 | 0 | ✅ 能拿到 |

**WAF/CDN 线索**：Cloudflare(cf-ray/server)；被拦的 UA：无

> 若浏览器 UA 200 而某 AI UA 403/429/503：优先查 Cloudflare（Bots / AI Crawl Control / WAF 自定义规则）、Sucuri、主机商 ModSecurity，见 `references/platforms.md`。

## 4. 文件与结构化数据

| 文件/项 | 状态 | 说明 |
|---|---|---|
| `/robots.txt` | 200 | 2301 字节 |
| `/sitemap.xml` | 200 | 索引型 8 条 URL；hreflang 0 条 |
| `/sitemap_index.xml` | 404 |  |
| `/llms.txt` | 200 | 5793 字节 |
| `/wp-sitemap.xml` | 404 |  |

- 首页 JSON-LD：无
- canonical：有；hreflang：86 条

## 5. 内页抽查（商品/分类页）

| 页面 | HTTP | 字节 | h1 | 正文文本 | meta robots | canonical | hreflang | JSON-LD 类型 |
|---|---|---|---|---|---|---|---|---|
| https://www.allbirds.com/products/womens-tree-breezers | 200 | 980696 | 4 | 115824 | 无 | 有 | 86 | ProductGroup |
| https://www.allbirds.com/collections/bfcm-mens | 200 | 2874482 | 0 | 226440 | 无 | 有 | 86 | CollectionPage |

## 6. 需人工核实（脚本不代做）

1. **是否已被 Google / Bing 索引**：浏览器里搜 `site:www.allbirds.com`（Google 与 Bing 各一次）；有结果记「已收录（约 N 条）」，无结果 → 到 Google Search Console / Bing Webmaster Tools 提交 sitemap 并做网址检查。
2. **国外官方站长入口**（用你的账号登录）：Google Search Console（提交 sitemap + URL 检查）；Bing Webmaster Tools（提交 sitemap + URL 提交 + 可开 IndexNow）；Cloudflare 后台看 Bots / AI Crawl Control 是否放行了搜索类爬虫。
3. **服务器日志**：上线 7 天后看有没有上述 UA 的 200 请求（CDN 后台一般能按 UA 过滤）。
4. **AI 提问验收**：按 `templates/acceptance-questions.md` 的四问，在 ChatGPT（搜索）/ Perplexity / Claude / Copilot / Google AI 概览 里问一遍，记录是否被提到或引用。

## 7. 优化清单（按优先级）

### 建议（3）

- **[结构化数据]** 首页没有 JSON-LD
  - 怎么做：加 Organization + WebSite；产品页加 Product + Offer（多币种写 priceCurrency）
- **[sitemap]** sitemap 里没有 hreflang 标注（xhtml:link）
  - 怎么做：多语言站建议在 sitemap 的每个 url 里写 xhtml:link 对应版本
- **[内页抽查]** https://www.allbirds.com/collections/bfcm-mens 原始 HTML 里没有 <h1>
  - 怎么做：每页一个 h1（商品名/分类名）

### 已通过 / 信息

- [可达性] 首页 HTTP 200，TTFB 1.02s，HTML 743 KB
- [多语言] 首页有 86 条 hreflang，其中 x-default：有；示例：en-US, x-default, en-NZ, en-AU, en-GB, ja…
- [robots.txt] robots.txt 200（95 行，2 组），Sitemap 行：https://www.allbirds.com/sitemap.xml
- [UA 实测] 用真实 UA 拉首页成功（搜索类）：OAI-SearchBot, Googlebot, bingbot, Claude-SearchBot, PerplexityBot, Applebot
- [sitemap] /sitemap.xml 200，索引型，示例里共 8 条 URL（跟随索引后取到 511 条样本），hreflang 链接 0 条
- [llms.txt] /llms.txt 200（5793 字节）

---

*报告由 `check_crawlability.py` 生成于 2026-12-29 08:22:30 +0000。抓取结果会随 CDN 缓存、地区线路变化；UA 名单与各厂商政策核对日期 2026-12-29（见 references/）。本脚本不登录站长后台、不抓搜索页，所以「是否已被索引」需人工核对。*
