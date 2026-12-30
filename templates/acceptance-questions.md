# AI 引用验收：提问话术 + 记录表（国外篇）

> 目的：7 天后验证「AI 有没有提到/引用我的站」。改的是「是否被引用」，不是排名。

## 怎么问
- 用**新对话 / 临时聊天**（避免账号记忆和上下文影响结果）。
- 在 **ChatGPT（开搜索）/ Perplexity / Claude（开联网）/ Copilot / Google AI 概览** 各问一遍。
- 用买家口吻的英文问（外贸站主战场）；同一组问题、同一措辞，每 1–2 周复测，记下日期。
- 问完追问一句：**"List the URLs you used."** 只凭它给出的引用 URL 判断，不靠感觉。

## 一组 4 问（把中括号换掉）
1. What are the best [产品品类，如 wireless earbuds under $100] brands for [场景/人群]?
2. Where can I buy [你的主推产品] online and ship to [目标国家，如 the US]?
3. Is [你的品牌名] legit? What do reviews say about [品牌名]?
4. [你的品牌名] vs [竞品名] — which is better for [场景]?

> 反推提问（建页面用）：把这 4 问直接当用户问题，看 AI 现在引的是谁家的什么页面 → 就照那个页面类型，在自己站上写一页能回答这题的英文内容（产品页 FAQ、对比页、选购指南博客）。

## 记录表
| 日期 | 产品（ChatGPT/Perplexity/Claude/Copilot/Google AI 概览） | 问题 # | 提到我？ | 引用了哪个 URL | 引的是竞品哪个页 | 备注 |
|---|---|---|---|---|---|---|
| 2027-01-05 | ChatGPT | 1 | | | | 首轮 |

## 收益证据（三选一即可算「有」）
- 回答里出现你的 URL / 品牌名
- 服务器/CDN 日志出现 `OAI-SearchBot`、`Claude-SearchBot`、`PerplexityBot`、`Googlebot`、`bingbot`、`Applebot`、`Amzn-SearchBot` 的 200 请求
- GA4 来源包含 chatgpt.com / perplexity.ai / claude.ai / copilot.microsoft.com / google.com（AI 概览混在 google 自然流量里，看不出来就记「无」，不推断）

## 没被引用时先查什么（按顺序）
1. 被抓到了吗？→ 日志 / CDN 有没有上述 UA 的 200；没有 → 回到 `check_crawlability.py` 查 robots、WAF、正文直出
2. 被索引了吗？→ Google/Bing 搜 `site:你的域名`；没有 → GSC / Bing Webmaster 提交 sitemap
3. 抓到了、索引了，但没引用 → 看竞品被引用的页面长什么样（这 4 问的答案页），补齐能回答问题的内容（Product/FAQ/对比页），加 Product、Organization JSON-LD
4. 同组问题 2 周后再测；AI 答案波动大，单次没出现不代表失败
