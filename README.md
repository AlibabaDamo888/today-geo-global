# today-geo-global

```yaml
skill: today-geo-global
repo: https://github.com/AlibabaDamo888/today-geo-global
for: Today (todayai.cn) local skill
category: geo
what: "外贸独立站 AI 搜索优化（GEO）· 国外篇：输入域名 → 体检 → 中文报告与优化清单；附国外 AI 爬虫 UA 卡与模板。"
use_when:
  - "做外贸独立站，想让 ChatGPT / Perplexity / Copilot / Google AI 概览 搜到并引用自家店铺"
  - "输入一个独立站域名，查 robots / WAF / 正文直出 / sitemap / JSON-LD / hreflang 有没有问题"
  - "写 robots.txt、sitemap、Product / Organization JSON-LD、hreflang、llms.txt"
  - "查某家国外 AI 的爬虫 UA 和官方站长入口"
not_for:
  - "国内 AI（豆包、DeepSeek、元宝、文心、Kimi、通义、夸克）→ 用 today-geo-cn"
  - "买广告、付费收录、刷量"
triggers:
  - "外贸独立站 GEO"
  - "独立站 AI 搜索优化"
  - "AI 体检"
  - "AI 爬虫"
  - "GPTBot 能不能抓"
  - "OAI-SearchBot"
  - "robots.txt 怎么写放行 AI"
  - "ChatGPT 搜不到我的店"
  - "Perplexity 引用竞品"
skill_path: ~/.today/skills/user/today-geo-global/SKILL.md
install: |
  cp -r today-geo-global ~/.today/skills/user/today-geo-global
commands:
  - "python3 scripts/check_crawlability.py yourstore.com --out report.md"
  - "python3 scripts/check_crawlability.py yourstore.com --profile all --pages 3"
  - "bash templates/curl-selfcheck.sh https://yourstore.com/"
input: "一个独立站域名（可选：平台、主语言/币种）"
output: "中文体检报告（严重/建议/可选 + 优化清单）+ 可套用的模板文件"
runtime: "Python 3 标准库脚本（无第三方依赖）；数据截至 2026-12-29"
upstream: null
upstream_stars: null
upstream_license: null
license: MIT
modified_from_upstream: false
```

> 上面是给 AI 读的固定摘要字段；下面是人读的说明。

## 是什么 · 给谁用 · 是否免费 · 要不要注册

- **是什么**：给**外贸独立站**做 AI 搜索优化（GEO）的工具。输入一个域名，脚本实地检查 robots.txt、Cloudflare/WAF、各 AI 爬虫 UA 能不能抓到首页和商品/分类页、页面是否正文直出、sitemap / JSON-LD / canonical / hreflang / llms.txt 是否齐全，输出中文体检报告和按优先级排的优化清单；另有国外各家 AI 爬虫 UA 卡片与 robots / sitemap / JSON-LD 模板。
- **给谁用**：做跨境电商独立站（Shopify、WooCommerce、自建）的站长/运营，希望店铺被 ChatGPT、Google AI 概览、Perplexity、Copilot、Claude 搜到并引用。
- **是否免费**：免费，MIT。
- **要不要注册**：跑体检、看卡片、抄模板都不用。只有 Google Search Console、Bing Webmaster Tools、Cloudflare 后台要用站长自己的账号。

## 目录

- `SKILL.md` — 入口：5 步流程、体检项判定、厂商速查、平台要点、7 天清单、验收话术
- `references/vendors.md` — 10 张厂商卡（OpenAI、Google、Anthropic、Apple、Microsoft、Perplexity、Meta、Amazon、Common Crawl、Cloudflare）
- `references/platforms.md` — Shopify / WooCommerce / WordPress / Cloudflare / 多语言 / 多币种 的设置与常见坑
- `references/sources.md` — 来源编号、日期、核实级别
- `references/github-robots-2026-12-29.md` — github.com robots 摘录（内容放 GitHub 时参考）
- `templates/` — robots（放行 / 禁训练 / 电商）、sitemap（单语 / 多语言）、llms.txt、JSON-LD（Product+Offer / Organization）、hreflang、curl 自检、验收提问、7 天清单、示例报告
- `scripts/check_crawlability.py` — 体检脚本（输入域名 → 中文报告）

## 脚本怎么用

```bash
# 最常用：一个域名出中文体检报告
python3 scripts/check_crawlability.py yourstore.com --out report.md

# 国内外两套 AI 一起查，多抽几个内页
python3 scripts/check_crawlability.py https://yourstore.com --profile all --pages 3

# 机器可读
python3 scripts/check_crawlability.py yourstore.com --json
```

退出码：0 = 报告已生成；1 = 加 `--strict` 时有「严重」项；2 = 用法错；3 = 站点打不开。

## 实测（2026-12-29，Today Linux 沙箱）

- `python3 scripts/check_crawlability.py https://www.allbirds.com/`（Shopify + Cloudflare，示例报告见 `templates/example-report.md`）：严重 0、建议 3；12 个 AI UA 全部 200；robots 200；sitemap 200；llms.txt 200；hreflang 86 条。
- 数据来源为当日直读的官方文档与实时抓取；未读到的标「未核实」。
