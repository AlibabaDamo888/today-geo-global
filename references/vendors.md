# 国外 AI 厂商 · 收录/抓取机制卡片

查询日期统一为 **2026-12-29**。适用场景：**外贸独立站**（跨境 DTC / B2B 英文站）想让国外 AI 搜到并引用。核实级别：**官方直读**（官方页面 200 且读到正文）／**官方镜像**（官方页 JS 渲染或 403，经镜像或官方转述核对）／**二手**／**未核实**。来源编号见 `sources.md`。

字段：产品/公司 · 爬虫 UA · 用途 · robots 写法 · 官方入口 · 对独立站怎么做（GEO 动作） · 是否收录 GitHub（内容放 GitHub 时参考） · 来源与核实。

---

## 1. OpenAI（ChatGPT 搜索）

- **产品 / 公司**：ChatGPT 搜索、Custom GPT、GPT Actions；OpenAI
- **爬虫 UA**（官方爬虫概览页列 4 个）：
  - `GPTBot` — 抓取可能用于训练生成式 AI 基础模型的内容。UA 形如 `… compatible; GPTBot/1.1; +https://openai.com/gptbot`（官方页 openai.com/gptbot 308 跳 platform.openai.com/docs/bots）
  - `OAI-SearchBot` — 让网站内容出现在 ChatGPT 搜索结果中
  - `ChatGPT-User` — 执行由 ChatGPT 或自定义 GPT 用户发起的访问
  - `OAI-AdsBot` — 核验提交到 ChatGPT 的广告落地页、判断广告展示相关性
- **用途拆解**：四个 UA 彼此独立；可允许 OAI-SearchBot（进搜索）同时禁止 GPTBot（不训练）。若两者都允许，OpenAI 可能只抓一次两用。改 robots.txt 后约 **24 小时**生效。[S1][S2]
- **robots 写法**：`User-agent: OAI-SearchBot` + `Allow: /`（要进 ChatGPT 搜索必须放它，不是 GPTBot）；只挡训练：`User-agent: GPTBot` + `Disallow: /`；`ChatGPT-User` 是用户触发，**robots 不保证生效**，要挡只能服务端/WAF。
- **官方站长/提交入口**：**无**「提交给 ChatGPT 收录」入口。官方文档：https://platform.openai.com/docs/bots （Bash curl 403、JS 渲染；正文经 w3cschool 镜像核对 → 官方镜像）
- **是否收录 GitHub**：未见官方声明；github.com robots.txt 把 GPTBot/OAI-SearchBot/ChatGPT-User 与 Claude、Perplexity 同组（`Crawl-delay: 1`，部分路径 Allow/Disallow，如 `/search`、`/gist/` 禁）→ 仓库页可抓，但不是全站放行。[S15]
- **独立站怎么做**：robots 放行 `OAI-SearchBot`（想进 ChatGPT 搜索靠它，不是 GPTBot）；商品/分类页正文静态直出（curl 自检 `h1` > 0），加 `Product` + `Offer` JSON-LD；`llms.txt` 可选（OpenAI 爬虫会访问 llms 的说法是二手，不指望它）。
- **核实**：官方镜像（platform.openai.com 403；镜像为 2026 年文档）。

## 2. Google（Gemini、AI 概览 / AI 模式）

- **产品 / 公司**：Google 搜索（AI 概览、AI 模式）、Gemini；Google
- **爬虫 UA**：
  - `Googlebot` — 搜索抓取。UA 例 `Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)`；IP 清单 `https://developers.google.com/search/apis/ipranges/googlebot.json`；反向 DNS `crawl-*.googlebot.com`。[S3]
  - `Google-Extended` — **不是 UA，是控制 token**，只控制 Gemini 训练与 grounding，**不影响 Google 搜索收录和排名**。[S3][S4]
- **用途拆解**：[S4]（gen-ai-controls，页面末更 2026-12-10）
  - Googlebot 允许时 → Google 搜索（含 AI 概览 / AI 模式）与 Gemini 可用内容。
  - 不想让内容进搜索的生成式 AI：用 Search Console 里的 Search 生成式 AI 设置，不禁 Google-Extended。
  - 禁 Google-Extended → 保留搜索收录，但不用于 Gemini 训练/grounding。
  - 细粒度：robots meta `nosnippet`、`max-snippet`、`data-nosnippet`、`noindex`。
- **robots 写法**：放行 `User-agent: Googlebot` + `Allow: /`；不想给 Gemini 训练另起 `User-agent: Google-Extended` + `Disallow: /`。
- **官方入口**：Google Search Console（https://search.google.com/search-console/ ，提交 sitemap、URL 检查）；Google 官方「常见抓取器」文档见 [S3]。
- **是否收录 GitHub**：github.com robots 无 Googlebot 专组 → 走 `*` 组（一般路径允许，`/search`、`/gist/`、`/copilot/` 等禁）。[S15]
- **独立站怎么做**：Search Console 验证域名、提交 sitemap（站长本人账号）；首页放 `Organization` + `WebSite` JSON-LD，商品页放 `Product`；Googlebot 必须放行（AI 概览与 AI 模式用的是 Google 索引）。
- **核实**：官方直读（developers.google.cn，中文；developers.google.com 直连超时）。

## 3. Anthropic（Claude）

- **产品 / 公司**：Claude、Claude 搜索；Anthropic
- **爬虫 UA**（官方支持文章列 3 个）：
  - `ClaudeBot` — 训练 Claude 模型
  - `Claude-User` — 用户发起的访问（如让 Claude 读某个 URL 摘要）
  - `Claude-SearchBot` — 搜索相关（用于 Claude 搜索回答）
- **robots 写法**：官方支持页说明站点可在 robots.txt 直接用 `ClaudeBot` 等 token 控制；官方也说明会同时看 aipref 等新偏好，**robots.txt 里直接点名 ClaudeBot 的规则优先**。放行：`User-agent: Claude-SearchBot` / `Allow: /`；禁训练：`User-agent: ClaudeBot` / `Disallow: /`。
- **官方入口**：无站长提交入口。来源：https://support.anthropic.com/en/articles/8896518-does-anthropic-crawl-data-from-the-web-and-how-can-site-owners-block-the-crawler （200，直读）
- **是否收录 GitHub**：github.com robots 把三个 Claude token 归入与 OpenAI/Perplexity 同组（Crawl-delay 1，部分路径禁）。[S15]
- **独立站怎么做**：robots 放行 `Claude-SearchBot`（进 Claude 搜索）；`ClaudeBot` 训练可单独封；`Claude-User` 绕过 robots，挡不住。
- **核实**：官方直读。

## 4. Apple（Siri、Spotlight、Apple Intelligence）

- **产品 / 公司**：Siri、Spotlight、Safari 搜索建议、AI 实时回答；Apple
- **爬虫 UA**：
  - `Applebot` — 搜索、Siri、Spotlight 及 AI 实时回答所用内容
  - `Applebot-Extended` — 控制内容是否用于 Apple 训练生成式模型（可 opt-out）
- **robots 写法**：放行 `User-agent: Applebot` / `Allow: /`；opt-out 训练：`User-agent: Applebot-Extended` / `Disallow: /`。
- **官方入口**：无站长平台；联系 `applebot@apple.com`；文档 https://support.apple.com/en-us/119829 （200，页面更新 2026-09-04）
- **是否收录 GitHub**：github.com robots 无 Applebot 专组 → 走 `*` 组。[S15]
- **独立站怎么做**：放行 `Applebot` 即可（Siri / Spotlight 会实时取页面）；不额外提交，无站长平台。
- **核实**：官方直读。

## 5. Microsoft（Bing、Copilot）

- **产品 / 公司**：Bing 搜索、Copilot 联网检索；Microsoft
- **爬虫 UA**（Bing 官方「Bing crawlers」页）：`bingbot`（UA 含 `bingbot/2.0; +http://www.bing.com/bingbot.htm`）、`adidxbot`（Bing Ads）、`BingPreview`（页面预览）
- **robots 写法**：`User-agent: bingbot` / `Allow: /`；控速可在机器人指令里设 `Crawl-delay` 或用 Bing Webmaster Tools 的 Crawl control 降速；用官方「Verify Bingbot」工具按 IP 验真。
- **官方入口**：
  - Bing Webmaster Tools（https://www.bing.com/webmasters）——注册站点、提交 URL、提交 sitemap、索引诊断
  - IndexNow（https://www.indexnow.org ，200）——推送变更 URL，Bing 等接入
  - Copilot 检索依赖 Bing 索引（Microsoft 文档/第三方共识，二手）
- **是否收录 GitHub**：github.com robots 有 Bing 专组（`bingbot`/`adidxbot`/`BingPreview`），`tarball/zipball` 等禁、其余放行。[S15]
- **独立站怎么做**：Bing Webmaster Tools 是最省事的「官方提交」——验证域名、交 sitemap、开 IndexNow；Copilot 检索吃 Bing 索引，所以这一步别省。
- **核实**：Bing 官方 crawl 文档已直读；Copilot 依赖 Bing 为二手。

## 6. Perplexity

- **产品 / 公司**：Perplexity 搜索、Comet 浏览器、Perplexity 助手；Perplexity AI
- **爬虫 UA**：
  - `PerplexityBot` — 在 Perplexity 搜索结果里展示并链接网站；官方称不用于训练基础模型。完整 UA：`Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; PerplexityBot/1.0; +https://perplexity.ai/perplexitybot)`
  - `Perplexity-User` — 用户提问时按需访问页面取内容；**不遵守 robots.txt**（第三方；官方文档亦说明为按需抓取）。UA：`… compatible; Perplexity-User/1.0; +https://perplexity.ai/perplexity-user`
- **robots 写法**：`User-agent: PerplexityBot` / `Allow: /`（官方建议放行）；IP 段见官方文档（会变）。
- **官方入口**：无站长提交入口。官方文档 https://docs.perplexity.ai/guides/bots （直连超时；正文经 apifox 官方文档镜像核对）。
- **是否收录 GitHub**：github.com robots 把 PerplexityBot/Perplexity-User 与 OpenAI、Claude 同组（Crawl-delay 1）。[S15]
- **独立站怎么做**：robots 放行 `PerplexityBot`（它引用时列来源 URL）；Perplexity 的答案里直接能数到你被引了几次，是最好验收的一家。
- **核实**：官方镜像 + 二手（Perplexity-User 不遵守 robots 见第三方）。

## 7. Meta（Facebook / Instagram AI）

- **产品 / 公司**：Meta AI（Llama）、Facebook/Instagram 链接预览；Meta
- **爬虫 UA**（Meta 官方 Crawler 页）：
  - `facebookexternalhit/1.1` — 链接预览（UA `facebookexternalhit/1.1 (+http://www.facebook.com/externalhit_uatext.php)`）
  - `facebookcatalog/1.0` — 商品目录
  - `meta-externalagent` — Meta AI 相关抓取（训练/改进）
- **robots 写法**：官方示例直接用 robots.txt 控制：`User-agent: meta-externalagent` / `Allow: /` 或 `Disallow: /private/`；Meta 说按常见 robots 标准（不用 NoAI 一类新标签）。官方也写明：安全/诚信类检查可能绕过 robots。
- **官方入口**：无站长提交入口；联系 `webmasters@meta.com`；IP 按 AS32934。官方页已直读（2026-12-29）。
- **是否收录 GitHub**：github.com robots 无 Meta 专组 → 走 `*` 组。
- **独立站怎么做**：Meta AI 不是主要流量源；`Meta-ExternalAgent` 放行或封按训练偏好定；`facebookexternalhit` 是链接预览，封了社媒分享会没图。
- **核实**：官方直读（第三方另称有 `Meta-ExternalFetcher` 等 5 个 token，官方页本次只读到上述 3 个 → 其余标「未核实」）。

## 8. Amazon（Alexa+、Rufus 购物助手）

- **产品 / 公司**：Alexa+、Amazon 购物助手、Amazon 搜索；Amazon
- **爬虫 UA**（官方 Amazonbot 页，页面末更 2026-12-14）：
  - `Amazonbot` — 抓取网站内容以改进 Alexa 问答等（UA 例 `… compatible; Amazonbot/0.1; …`）
  - `Amzn-SearchBot` — 搜索
  - `Amzn-User` — 用户触发访问
- **robots 写法**：`User-agent: Amazonbot` / `Allow: /` 或 `Disallow: /`；页面写明**不支持 crawl-delay**（给了也不生效）。
- **官方入口**：无站长提交入口；联系 `amazonbot@amazon.com`；IP 列表 `https://amzndevresources.com/amazonbot/amazonbot-ip-addresses.json`；Amazon Content Partners 已授权站点有 +1% 佣金。
- **是否收录 GitHub**：无专组 → `*`。
- **独立站怎么做**：想进 Alexa+ / Rufus 的购物回答就放行 `Amzn-SearchBot` 与 `Amzn-User`；商品页 Product JSON-LD 写全（价格、库存、发货地）。
- **核实**：官方直读。

## 9. Common Crawl（不是 AI 产品，是给 AI 供料的语料库）

- **爬虫 UA**：`CCBot`；遵循 `nofollow`。
- **robots 写法**：`User-agent: CCBot` / `Allow: /`；不想进公共语料 `Disallow: /`。
- **官方入口**：无站长提交；官方 FAQ 页有说明。
- **为什么要管**：很多模型训练用 Common Crawl 数据，封它会影响所有基于 CC 的模型，不会影响 Google/Bing 搜索。
- **核实**：官方直读。

## 10. Cloudflare AI Crawl Control（站点在 Cloudflare 后面时必看）

- **是什么**：Cloudflare 的 AI 爬虫管控（产品页 https://www.cloudflare.com/ai-crawl-control/ ，200）。按第三方解读，Cloudflare 自 2025-09-15 起默认拦截「混合用途（训练+Agent）」AI 爬虫、放行搜索类；「一键放行」在后台 AI Crawl Control 面板里按类别开关。[S16 二手]
- **独立站怎么做**：独立站挂 Cloudflare 很常见——上线后跑 `check_crawlability.py`，若「浏览器 UA 200 但 AI UA 403」就是它；到 Security → Bots / AI Crawl Control / WAF 放行搜索类。详见 `references/platforms.md` 第 4 节。
- **核实**：产品页官方直读（200）；默认策略细节为二手。

---

## 附：未核实 / 仅第三方提到（别写死）

| 厂商 | 传闻 | 本次核实状态 |
|---|---|---|
| Mistral | `MistralAI-User/1.0`（UA 指向 docs.mistral.ai/robots） | **未核实**（只第三方目录站） |
| xAI / Grok | 无官方爬虫文档；第三方称用其他家索引、UA 不稳 | **未核实** |
| DuckDuckGo | `DuckAssistBot`（AI 摘要） | **未核实**（本轮未取到官方页） |
| Yandex | `YandexBot`；IndexNow 参与方 | **未核实**（本轮未直读官方） |
| Cohere | `cohere-ai` | **未核实**（旧第三方记录，官方无公开页） |
| Meta 其他 token | `Meta-ExternalFetcher`、`meta-externalads` 等 | **未核实**（官方页仅读到 3 个） |
| OpenAI `OAI-AdsBot` | 出现在官方文档镜像与第三方 | 官方镜像 |

> 遇到表里没有的厂商：先搜它的官方 docs/help 域名里有没有 "bot / crawler / robots.txt" 页；找不到就标「未核实」，不要凭第三方目录写死。
