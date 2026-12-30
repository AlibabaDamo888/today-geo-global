#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""外贸独立站 AI 搜索优化（GEO）体检脚本 —— 输入一个域名，输出中文体检报告。

用法：
    python3 check_crawlability.py example.com
    python3 check_crawlability.py https://example.com --profile all --out report.md
    python3 check_crawlability.py example.com --json > report.json

选项：
    --profile global|cn|all   检查哪套 AI 爬虫（global=国外，cn=国内，all=两套都查）
    --pages N                 额外抽查几个内页（商品/分类页），默认 2；0=不抽查
    --timeout S               单次请求超时秒数，默认 15
    --out FILE                把 Markdown 报告写到文件
    --json                    只输出机器可读 JSON 到 stdout（报告可另用 --out 写文件）
    --strict                  有「严重」项时退出码 1（默认 0=报告已生成，2=用法错，3=站点打不开）
    --no-color                纯文本（本脚本从不输出颜色）

只依赖 Python 3 标准库。数据来源：实时抓取 + 内置的 UA 名单（截至 2026-12-29 核实，见 references/）。
脚本不会替你登录 Google/Bing 站长后台，也不会自动判断「是否已被 Google/Bing 收录」（搜索页会反爬，结果不可靠），
这部分在报告里列为「需人工核实」并给出步骤。
"""
import argparse
import gzip
import html as htmllib
import json
import re
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

DEFAULT_PROFILE = "global"   # __PROFILE__

UA_BROWSER = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
              "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36")

# type: search=搜索/引用类（放行才有机会被 AI 引用） train=训练类 user=用户触发类（robots 不保证拦得住）
GLOBAL_BOTS = [
    ("OAI-SearchBot", "search", "OpenAI / ChatGPT 搜索", "https://openai.com/searchbot"),
    ("ChatGPT-User", "user", "OpenAI / 用户发起的访问", "https://openai.com/chatgpt-user"),
    ("GPTBot", "train", "OpenAI / 训练", "https://openai.com/gptbot"),
    ("Googlebot", "search", "Google 搜索（含 AI 概览）", "http://www.google.com/bot.html"),
    ("bingbot", "search", "Bing 搜索 / Copilot 检索", "http://www.bing.com/bingbot.htm"),
    ("Claude-SearchBot", "search", "Anthropic / Claude 搜索", "https://support.anthropic.com/en/articles/8896518"),
    ("Claude-User", "user", "Anthropic / 用户发起", "https://support.anthropic.com/en/articles/8896518"),
    ("ClaudeBot", "train", "Anthropic / 训练", "https://support.anthropic.com/en/articles/8896518"),
    ("PerplexityBot", "search", "Perplexity 搜索引用", "https://perplexity.ai/perplexitybot"),
    ("Perplexity-User", "user", "Perplexity / 用户发起", "https://perplexity.ai/perplexity-user"),
    ("Applebot", "search", "Apple / Siri、Spotlight", "https://support.apple.com/en-us/119829"),
    ("Amazonbot", "train", "Amazon / Alexa+、Rufus", "https://amazonbot-ip-addresses.s3.amazonaws.com/amazonbot-ip-addresses.json"),
    ("Amzn-SearchBot", "search", "Amazon 搜索", "https://developer.amazon.com"),
    ("Meta-ExternalAgent", "train", "Meta AI", "https://developers.facebook.com/docs/sharing/webmasters/web-crawlers"),
    ("CCBot", "train", "Common Crawl 公共语料", "https://commoncrawl.org"),
]
# 只在 robots 里判断的 token（没有独立 UA 或本脚本不发请求）
GLOBAL_ROBOTS_ONLY = ["Google-Extended", "Applebot-Extended", "OAI-AdsBot"]

CN_BOTS = [
    ("Bytespider", "search", "字节 / 豆包、头条搜索", "https://zhanzhang.toutiao.com"),
    ("Baiduspider", "search", "百度 / 文心、百度 AI 搜索", "http://www.baidu.com/search/spider.html"),
    ("Sogou web spider", "search", "搜狗搜索（腾讯）", "https://zhanzhang.sogou.com"),
    ("YisouSpider", "search", "神马 / 夸克（阿里）", "https://zhanzhang.sm.cn"),
    ("360Spider", "search", "360 搜索 / 纳米 AI 搜索", "https://zhanzhang.so.com"),
    ("Kimi-SearchBot", "search", "Kimi 搜索索引", "https://www.kimi.com/policies/kimi-crawlers"),
    ("Kimi-User", "user", "Kimi / 用户发起", "https://www.kimi.com/policies/kimi-crawlers"),
    ("KimiBot", "train", "Kimi 训练", "https://www.kimi.com/policies/kimi-crawlers"),
]
CN_ROBOTS_ONLY = ["Baiduspider-render", "Sogou Explorer"]

SEVERE, SUGGEST, OPTIONAL, INFO = "严重", "建议", "可选", "信息"

IMPORTANT_PATHS = ["/robots.txt", "/sitemap.xml", "/sitemap_index.xml", "/llms.txt", "/wp-sitemap.xml"]


def now_str():
    return time.strftime("%Y-%m-%d %H:%M:%S %z")


def normalize(url):
    url = url.strip()
    if not re.match(r"^https?://", url, re.I):
        url = "https://" + url
    p = urllib.parse.urlsplit(url)
    return f"{p.scheme}://{p.netloc}"


def fetch(url, ua, timeout=15, accept_lang="en-US,en;q=0.9,zh-CN;q=0.8"):
    """返回 dict: status, headers, body(bytes), ttfb, total, error"""
    req = urllib.request.Request(url, headers={
        "User-Agent": ua,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": accept_lang,
        "Accept-Encoding": "gzip",
    })
    ctx = ssl.create_default_context()
    t0 = time.time()
    try:
        r = urllib.request.urlopen(req, timeout=timeout, context=ctx)
        ttfb = time.time() - t0
        raw = r.read()
        status = r.status
        headers = dict(r.headers.items())
        final = r.geturl()
    except urllib.error.HTTPError as e:
        ttfb = time.time() - t0
        try:
            raw = e.read()
        except Exception:
            raw = b""
        status = e.code
        headers = dict(e.headers.items()) if e.headers else {}
        final = url
    except Exception as e:  # noqa: BLE001
        return {"status": None, "headers": {}, "body": b"", "ttfb": time.time() - t0,
                "total": time.time() - t0, "error": str(e), "final": url}
    if (headers.get("Content-Encoding") or headers.get("content-encoding") or "").lower() == "gzip":
        try:
            raw = gzip.decompress(raw)
        except Exception:
            pass
    return {"status": status, "headers": {k.lower(): v for k, v in headers.items()}, "body": raw,
            "ttfb": ttfb, "total": time.time() - t0, "error": None, "final": final}


def text_of(body_bytes):
    try:
        return body_bytes.decode("utf-8", "replace")
    except Exception:
        return ""


# ---------------- robots.txt ----------------

def parse_robots(text):
    groups = []
    cur = None
    last_was_ua = False
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        k, v = [x.strip() for x in line.split(":", 1)]
        kl = k.lower()
        if kl == "user-agent":
            if cur is None or not last_was_ua:
                cur = {"agents": [], "rules": [], "crawl_delay": None}
                groups.append(cur)
            cur["agents"].append(v.lower())
            last_was_ua = True
        elif kl in ("allow", "disallow"):
            last_was_ua = False
            if cur is None:
                continue
            cur["rules"].append((kl == "allow", v))
        elif kl == "crawl-delay":
            last_was_ua = False
            if cur is not None:
                try:
                    cur["crawl_delay"] = float(v)
                except ValueError:
                    pass
        elif kl == "sitemap":
            last_was_ua = False
        else:
            last_was_ua = False
    return groups


def _robots_regex(pat):
    pat = re.escape(pat)
    pat = pat.replace(r"\*", ".*")
    if pat.endswith(r"\$"):
        pat = pat[:-2] + "$"
    return re.compile("^" + pat)


def robots_verdict(groups, token, path="/"):
    """Google 风格：最长匹配优先（Allow 胜平手）；无匹配默认允许。返回 (verdict, matched_rule, group_name)"""
    rules = []
    src = None
    for g in groups:
        if token.lower() in g["agents"]:
            rules += g["rules"]
            src = token
    if src is None:
        for g in groups:
            if "*" in g["agents"]:
                rules += g["rules"]
                src = "*"
                break
    if src is None:
        return "allow", "(无规则)", None
    best = None
    for allow, pat in rules:
        if pat == "":
            continue
        if _robots_regex(pat).match(path):
            score = len(pat)
            if best is None or score > best[0] or (score == best[0] and allow and not best[1]):
                best = (score, allow, pat)
    if best is None:
        return "allow", "(无匹配规则)", src
    return ("allow" if best[1] else "disallow"), best[2], src


def robots_crawl_delay(groups, token):
    for g in groups:
        if token.lower() in g["agents"] and g["crawl_delay"]:
            return g["crawl_delay"]
    for g in groups:
        if "*" in g["agents"] and g["crawl_delay"]:
            return g["crawl_delay"]
    return None


# ---------------- HTML analysis ----------------

def analyze_html(html):
    out = {}
    m = re.search(r"<title[^>]*>(.*?)</title>", html, re.S | re.I)
    out["title"] = htmllib.unescape(re.sub(r"\s+", " ", m.group(1)).strip())[:120] if m else ""
    m = re.search(r"<html[^>]*\blang\s*=\s*[\"']?([A-Za-z\-_]+)", html, re.I)
    out["lang"] = m.group(1) if m else ""
    m = re.search(r"<meta[^>]+name\s*=\s*[\"']?robots[\"']?[^>]*content\s*=\s*[\"']([^\"']+)", html, re.I)
    out["meta_robots"] = m.group(1).lower() if m else ""
    m = re.search(r"<link[^>]+rel\s*=\s*[\"']?canonical[\"']?[^>]*href\s*=\s*[\"']([^\"']+)", html, re.I)
    if not m:
        m2 = re.search(r"<link[^>]+href\s*=\s*[\"']([^\"']+)[\"'][^>]*rel\s*=\s*[\"']?canonical", html, re.I)
        m = m2
    out["canonical"] = htmllib.unescape(m.group(1)) if m else ""
    hreflangs = re.findall(r"<link[^>]+hreflang\s*=\s*[\"']([^\"']+)[\"'][^>]*>", html, re.I)
    if not hreflangs:
        hreflangs = re.findall(r"<link[^>]+rel\s*=\s*[\"']?alternate[\"']?[^>]*hreflang\s*=\s*[\"']([^\"']+)[\"']", html, re.I)
    out["hreflangs"] = hreflangs
    h1s = re.findall(r"<h1[^>]*>(.*?)</h1>", html, re.S | re.I)
    out["h1"] = [htmllib.unescape(re.sub(r"<[^>]+>", "", h)).strip()[:80] for h in h1s if h.strip()]
    h2s = re.findall(r"<h2[^>]*>", html, re.I)
    out["h2_count"] = len(h2s)
    out["jsonld_raw"] = re.findall(r"<script[^>]+application/ld\+json[^>]*>(.*?)</script>", html, re.S | re.I)
    types = []
    for block in out["jsonld_raw"]:
        try:
            data = json.loads(block.strip())
        except Exception:
            continue
        stack = [data]
        while stack:
            d = stack.pop()
            if isinstance(d, list):
                stack.extend(d)
            elif isinstance(d, dict):
                t = d.get("@type")
                if isinstance(t, list):
                    types.extend([x for x in t if isinstance(x, str)])
                elif isinstance(t, str):
                    types.append(t)
                if isinstance(d.get("@graph"), list):
                    stack.extend(d["@graph"])
    out["jsonld_types"] = sorted(set(types))
    body = re.sub(r"<!--.*?-->", " ", html, flags=re.S)
    body = re.sub(r"<(script|style|noscript|svg|template)[^>]*>.*?</\1>", " ", body, flags=re.S | re.I)
    body = re.sub(r"<[^>]+>", " ", body)
    body = htmllib.unescape(re.sub(r"\s+", " ", body)).strip()
    out["text_len"] = len(body)
    out["script_count"] = len(re.findall(r"<script\b", html, re.I))
    out["og"] = len(re.findall(r"<meta[^>]+property\s*=\s*[\"']og:", html, re.I))
    low = body.lower()
    out["js_only"] = (out["text_len"] < 300) or ("enable javascript" in low) or ("javascript is disabled" in low)
    return out


def detect_waf(headers, html):
    h = {k.lower(): v for k, v in headers.items()}
    clues = []
    if "cf-ray" in h or "cloudflare" in h.get("server", "").lower():
        clues.append("Cloudflare(cf-ray/server)")
    if "cf-mitigated" in h:
        clues.append("Cloudflare 挑战(cf-mitigated)")
    if "akamai" in (h.get("server", "") + h.get("x-akamai", "")).lower():
        clues.append("Akamai")
    if "cloudfront" in h.get("x-cache", "").lower() or "cloudfront" in h.get("via", "").lower():
        clues.append("CloudFront")
    if "sucuri" in h.get("x-sucuri-id", "").lower() or "x-sucuri-id" in h:
        clues.append("Sucuri")
    if "incap_ses" in h.get("set-cookie", "").lower() or "imperva" in h.get("server", "").lower():
        clues.append("Imperva")
    win = html[:3000].lower() if html else ""
    if any(s in win for s in ("just a moment", "attention required", "cf-error-details", "enable javascript and cookies to continue")):
        clues.append("挑战/验证页")
    if any(s in win for s in ("access denied", "request blocked", "you have been blocked")):
        clues.append("拦截页")
    return clues


def extract_links(html, base):
    host = urllib.parse.urlsplit(base).netloc.lower().replace("www.", "")
    links = []
    for m in re.finditer(r"<a[^>]+href\s*=\s*[\"']([^\"'#]+)[\"']", html, re.I):
        u = urllib.parse.urljoin(base + "/", htmllib.unescape(m.group(1)))
        p = urllib.parse.urlsplit(u)
        if p.scheme in ("http", "https") and p.netloc.lower().replace("www.", "") == host:
            clean = urllib.parse.urlunsplit((p.scheme, p.netloc, p.path, "", ""))
            if clean not in links:
                links.append(clean)
    return links


def pick_inner_pages(links, sitemap_urls, n):
    pats_prod = re.compile(r"(/products?/|/item/|/goods/|/dp/|/p/|/shop/)", re.I)
    pats_cat = re.compile(r"(/collections?/|/categor|/category/|/shop/?$|/c/|/list/)", re.I)
    cand = []
    pool = list(sitemap_urls) + list(links)
    for p in pool:
        if pats_prod.search(p) and p not in cand:
            cand.append(p)
        if len(cand) >= max(1, n // 2 if n > 1 else 1):
            break
    for p in pool:
        if pats_cat.search(p) and p not in cand:
            cand.append(p)
        if len(cand) >= n:
            break
    for p in pool:
        if len(cand) >= n:
            break
        if p not in cand and not re.search(r"\.(jpg|png|css|js|pdf|webp)$", p, re.I):
            cand.append(p)
    return cand[:n]


def analyze_sitemap(text, base, depth=0):
    locs = re.findall(r"<loc>\s*(?:<!\[CDATA\[)?\s*([^<\s]+)\s*(?:\]\]>)?\s*</loc>", text, re.I)
    locs = [htmllib.unescape(x) for x in locs]
    hreflang_n = len(re.findall(r"xhtml:link[^>]+hreflang", text, re.I))
    is_index = "<sitemapindex" in text[:2000].lower()
    return {"is_index": is_index, "locs": locs, "hreflang_links": hreflang_n}


# ---------------- audit core ----------------

def audit(domain, profile, n_pages, timeout):
    base = normalize(domain)
    r = {"domain": base, "time": now_str(), "profile": profile, "sections": {}, "items": [], "raw": {}}
    items = r["items"]

    def add(sev, area, text, fix=""):
        items.append({"sev": sev, "area": area, "text": text, "fix": fix})

    # 0. baseline
    base_r = fetch(base + "/", UA_BROWSER, timeout)
    if base_r["status"] is None:
        r["fatal"] = f"打不开 {base}/ ：{base_r['error']}"
        return r
    bhtml = text_of(base_r["body"])
    b_an = analyze_html(bhtml) if bhtml else {}
    r["raw"]["baseline"] = {k: base_r[k] for k in ("status", "ttfb", "total", "final", "error")}
    r["raw"]["headers"] = {k: base_r["headers"].get(k) for k in
                           ("server", "cf-ray", "x-powered-by", "x-cache", "via", "content-language", "strict-transport-security")}
    r["raw"]["baseline"]["bytes"] = len(base_r["body"])
    r["raw"]["html"] = {k: b_an.get(k) for k in ("title", "lang", "meta_robots", "canonical", "h1", "h2_count",
                                                   "jsonld_types", "text_len", "script_count", "js_only", "og")}
    r["raw"]["html"]["hreflangs"] = b_an.get("hreflangs", [])
    r["raw"]["waf"] = detect_waf(base_r["headers"], bhtml)
    r["raw"]["powered_by"] = base_r["headers"].get("x-powered-by", "") + " " + base_r["headers"].get("server", "")

    st = base_r["status"]
    if st >= 400:
        add(SEVERE, "可达性", f"首页返回 HTTP {st}（浏览器 UA）", "先让首页对访客 200，再谈 AI 抓取")
    else:
        add(INFO, "可达性", f"首页 HTTP {st}，TTFB {base_r['ttfb']:.2f}s，HTML {len(base_r['body'])/1024:.0f} KB")
    if base_r["ttfb"] > 1.5:
        add(SUGGEST, "性能", f"TTFB {base_r['ttfb']:.2f}s 偏慢（>1.5s）", "开 CDN/页面缓存或升级主机；AI 爬虫超时通常很短")
    if base_r["final"].rstrip("/") != base.rstrip("/") and base_r["final"].startswith("http"):
        add(SUGGEST, "可达性", f"首页发生了跳转：{base} → {base_r['final']}", "统一成 https + 不带/带 www 的单一版本，另 301")

    # meta robots
    mr = b_an.get("meta_robots", "")
    if "noindex" in mr:
        add(SEVERE, "页面结构", f"首页有 <meta name=robots content=\"{mr}\">（含 noindex）", "首页去掉 noindex；检查是不是 staging 设置带到了线上")

    # title / h1 / text
    if not b_an.get("title"):
        add(SEVERE, "页面结构", "首页没有 <title>", "加唯一标题，写「产品词 + 品牌」")
    if not b_an.get("h1"):
        add(SEVERE, "页面结构", "原始 HTML 里没有 <h1>", "把主标题放进 HTML（不要用图片/JS 生成）")
    if b_an.get("js_only") or b_an.get("text_len", 0) < 300:
        add(SEVERE, "渲染", f"原始 HTML 正文只有 {b_an.get('text_len', 0)} 字符，疑似主要靠 JS 渲染（script {b_an.get('script_count', 0)} 个）",
            "改成服务端渲染/静态 HTML（Shopify 用 Liquid 主题直出；WordPress 别用纯前端渲染；SPA 做 SSR/预渲染）")
    elif b_an.get("text_len", 0) < 800:
        add(SUGGEST, "渲染", f"原始 HTML 正文约 {b_an.get('text_len')} 字符，偏少", "把产品卖点、材质、物流等写进 HTML 文本/FAQ")
    out = b_an.get("hreflangs", [])
    if out:
        add(INFO, "多语言", f"首页有 {len(out)} 条 hreflang，其中 x-default：{'有' if 'x-default' in [x.lower() for x in out] else '无'}；示例：{', '.join(out[:6])}{'…' if len(out) > 6 else ''}")
        if not any(x.lower() == "x-default" for x in out):
            add(SUGGEST, "多语言", "hreflang 缺 x-default", "给默认/英文版加 hreflang=\"x-default\"")
        # self reference
        if not any(x.lower() == b_an.get("lang", "").lower() for x in out):
            add(SUGGEST, "多语言", "hreflang 里没看到与页面 lang 对应的自指条目", "每条 hreflang 组里每个页面都要包含自身（含 x-default）")
    elif b_an.get("lang", "").lower() in ("en", "en-us", "en-gb") or "shopify" in r["raw"]["powered_by"].lower():
        add(SUGGEST, "多语言", "首页未发现 hreflang 标签（单语言站可忽略）", "做多语言/多币种时，每页加互相对应的 hreflang + x-default")
    if not b_an.get("canonical"):
        add(SUGGEST, "页面结构", "首页没有 <link rel=canonical>", "每个页面输出自指 canonical，防筛选参数/多域名重复")
    jt = b_an.get("jsonld_types", [])
    if not jt:
        add(SUGGEST, "结构化数据", "首页没有 JSON-LD", "加 Organization + WebSite；产品页加 Product + Offer（多币种写 priceCurrency）")
    else:
        add(INFO, "结构化数据", "首页 JSON-LD 类型：" + ", ".join(jt))
        if not ({"Organization", "WebSite"} & set(jt)):
            add(OPTIONAL, "结构化数据", "首页 JSON-LD 缺 Organization / WebSite", "补一个 Organization（名称、logo、sameAs 社媒）")
    if not b_an.get("og", 0):
        add(OPTIONAL, "页面结构", "缺 og:title 等 Open Graph 标签", "补 og:title/og:description/og:image，社媒和部分 AI 会读")

    # 1. robots
    rb = fetch(base + "/robots.txt", UA_BROWSER, timeout)
    r["raw"]["robots"] = {"status": rb["status"], "error": rb["error"]}
    groups = []
    rbtxt = text_of(rb["body"]) if rb["status"] == 200 else ""
    if rb["status"] == 200:
        groups = parse_robots(rbtxt)
        sitemaps = re.findall(r"(?im)^\s*sitemap\s*:\s*(\S+)", rbtxt)
        r["raw"]["robots"]["sitemaps"] = sitemaps
        r["raw"]["robots"]["groups"] = len(groups)
        add(INFO, "robots.txt", f"robots.txt 200（{len(rbtxt.splitlines())} 行，{len(groups)} 组），Sitemap 行：{', '.join(sitemaps) if sitemaps else '无'}")
        if not sitemaps:
            add(SUGGEST, "robots.txt", "robots.txt 里没有 Sitemap: 行", "加一行 Sitemap: https://域名/sitemap.xml")
    else:
        add(SUGGEST, "robots.txt" if rb["status"] else "robots.txt",
            f"robots.txt 返回 {rb['status']}" + ("（没有 robots.txt 默认全部允许，但建议加一份放行规则）" if rb["status"] == 404 else ""),
            "在站点根目录放一份 robots.txt（可用 templates 里的模板）")
        sitemaps = []

    profile_bots = []
    if profile in ("global", "all"):
        profile_bots += [(t, k, n, u, "国外") for t, k, n, u in GLOBAL_BOTS] + [(t, "token", t, "", "国外") for t in GLOBAL_ROBOTS_ONLY]
    if profile in ("cn", "all"):
        profile_bots += [(t, k, n, u, "国内") for t, k, n, u in CN_BOTS] + [(t, "token", t, "", "国内") for t in CN_ROBOTS_ONLY]

    rbt = []
    star_blocked_root = False
    if groups:
        v_star, rule_star, _ = robots_verdict(groups, "*", "/")
        star_blocked_root = (v_star == "disallow" and rule_star == "/")
    for tok, kind, name, url, region in profile_bots:
        if groups:
            v, rule, src = robots_verdict(groups, tok, "/")
            cd = robots_crawl_delay(groups, tok)
        else:
            v, rule, src, cd = "allow", "(无 robots.txt)", None, None
        rbt.append({"token": tok, "kind": kind, "name": name, "region": region, "robots": v,
                    "rule": rule, "from_group": src, "crawl_delay": cd})
    r["raw"]["robots"]["verdicts"] = rbt
    if groups and star_blocked_root:
        add(SEVERE, "robots.txt", "`User-agent: *` 下有 `Disallow: /` —— 所有未单列的 AI 爬虫全被拦", "删掉 * 组的 Disallow: /，只对需要的路径/爬虫单独封")
    for x in rbt:
        if x["kind"] == "token":
            continue
        if x["robots"] == "disallow" and x["kind"] == "search":
            add(SEVERE, "robots.txt", f"{x['token']}（{x['name']}）被 robots 拦：Disallow {x['rule']}（来自 {x['from_group']} 组）",
                f"删掉这条规则，或给 `User-agent: {x['token']}` 写 `Allow: /`（见 templates/robots-*）")
        elif x["robots"] == "disallow" and x["kind"] == "train":
            add(OPTIONAL, "robots.txt", f"{x['token']}（训练类）被 robots 拦：{x['rule']}（不算错，只是不参与训练）")
    search_blocked = [x["token"] for x in rbt if x["kind"] == "search" and x["robots"] == "disallow"]
    if search_blocked and groups:
        r["raw"]["robots"]["search_blocked"] = search_blocked

    # 2. UA fetch matrix
    matrix = []
    fetch_bots = [b for b in profile_bots if b[1] in ("search", "train", "user")][:12]
    for tok, kind, name, url, region in fetch_bots:
        ua = f"Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); compatible; {tok}/1.0; +{url}"
        rr = fetch(base + "/", ua, timeout)
        hh = text_of(rr["body"])
        an = analyze_html(hh) if rr["status"] == 200 and hh else {}
        row = {"token": tok, "kind": kind, "name": name, "region": region, "status": rr["status"],
               "ttfb": rr["ttfb"], "bytes": len(rr["body"]), "error": rr["error"],
               "h1": len(an.get("h1", [])), "text_len": an.get("text_len", 0),
               "jsonld": len(an.get("jsonld_types", [])), "title": bool(an.get("title"))}
        row["blocked"] = bool(rr["status"] in (401, 403, 405, 406, 429, 503) or (rr["status"] == 200 and row["h1"] == 0 and row["text_len"] < 100))
        matrix.append(row)
    r["raw"]["matrix"] = matrix
    for m in matrix:
        if m["blocked"]:
            if m["kind"] == "search":
                add(SEVERE, "UA 实测", f"{m['token']} 被拦/拿不到内容：HTTP {m['status']}（首页 {m['bytes']} 字节，h1={m['h1']}）",
                    "多半是 Cloudflare/WAF/机器人防护按 UA 拦了；在 WAF 放行该 UA 或关掉「已验证机器人」拦截，见 references/platforms.md")
            elif m["kind"] == "train":
                add(SUGGEST, "UA 实测", f"{m['token']}（训练类）被拦：HTTP {m['status']}", "如果不打算被训练可忽略；想被训练就放行")
            else:
                add(SUGGEST, "UA 实测", f"{m['token']}（用户触发类）被拦：HTTP {m['status']}", "用户让 AI 读你页面时会失败，建议放行")
        elif m["kind"] == "search":
            if (m["text_len"] or 0) < 300 or m["h1"] == 0:
                pass  # 上面渲染已报
    if matrix:
        ok_search = [m["token"] for m in matrix if m["kind"] == "search" and not m["blocked"]]
        if ok_search:
            add(INFO, "UA 实测", f"用真实 UA 拉首页成功（搜索类）：{', '.join(ok_search)}")

    # WAF
    waf = r["raw"]["waf"]
    blk = [m["token"] for m in matrix if m["blocked"]]
    if waf or (blk and base_r["status"] == 200):
        r["raw"]["waf_assessment"] = {"clues": waf, "blocked_tokens": blk}
    if blk and base_r["status"] == 200 and ("Cloudflare" in " ".join(waf) or len(blk) >= 2):
        add(SEVERE, "WAF/CDN", f"浏览器 UA 200，但以下 AI 爬虫 UA 被拦：{', '.join(blk)}；CDN 线索：{', '.join(waf) or '无'}",
            "Cloudflare：Security → Bots → 放行已验证机器人 / AI Crawl Control 放行搜索类；或 WAF 自定义规则放行这些 UA")

    # 3. extra files
    files = {}
    for path in IMPORTANT_PATHS:
        rr = fetch(base + path, UA_BROWSER, timeout)
        files[path] = {"status": rr["status"], "bytes": len(rr["body"])}
    # robots sitemaps also
    for sm in r.get("raw", {}).get("robots", {}).get("sitemaps", []) or []:
        if sm not in files and urllib.parse.urlsplit(sm).netloc.lower().replace("www.", "") == urllib.parse.urlsplit(base).netloc.lower().replace("www.", ""):
            rr = fetch(sm, UA_BROWSER, timeout)
            files[urllib.parse.urlsplit(sm).path or "/sitemap.xml"] = {"status": rr["status"], "bytes": len(rr["body"])}
    sitemap_urls = []
    sm_ok = None
    for path, meta in files.items():
        if "sitemap" in path and meta["status"] == 200:
            rr = fetch(base + path, UA_BROWSER, timeout)
            info = analyze_sitemap(text_of(rr["body"]), base)
            meta["is_index"] = info["is_index"]
            meta["loc_count"] = len(info["locs"])
            meta["hreflang_links"] = info["hreflang_links"]
            if sm_ok is None:
                sm_ok = path
                sitemap_urls = info["locs"]
                if info["is_index"]:
                    for child in info["locs"][:3]:
                        cc = fetch(child, UA_BROWSER, timeout)
                        if cc["status"] == 200:
                            ci = analyze_sitemap(text_of(cc["body"]), base)
                            sitemap_urls += ci["locs"]
    r["raw"]["files"] = files
    r["raw"]["sitemap_sample"] = sitemap_urls[:10]
    r["raw"]["sitemap_total_sample"] = len(sitemap_urls)

    if sm_ok:
        meta = files[sm_ok]
        add(INFO, "sitemap", f"{sm_ok} 200，{'索引型' if meta.get('is_index') else '普通'}，示例里共 {meta.get('loc_count', 0)} 条 URL（跟随索引后取到 {len(sitemap_urls)} 条样本），hreflang 链接 {meta.get('hreflang_links', 0)} 条")
        if len(sitemap_urls) == 0:
            add(SUGGEST, "sitemap", "sitemap 没解析出 URL", "确认 sitemap 是标准 XML urlset/sitemapindex")
        if meta.get("hreflang_links", 0) == 0 and (out or "shopify" in r["raw"]["powered_by"].lower()):
            add(SUGGEST, "sitemap", "sitemap 里没有 hreflang 标注（xhtml:link）", "多语言站建议在 sitemap 的每个 url 里写 xhtml:link 对应版本")
    else:
        add(SUGGEST, "sitemap", "未找到可访问的 sitemap（试过 /sitemap.xml、/sitemap_index.xml、/wp-sitemap.xml 与 robots 指向）",
            "生成 sitemap.xml 放根目录并在 robots 里声明（Shopify 自带 /sitemap.xml；WordPress 5.5+ 自带 /wp-sitemap.xml）")
    if files.get("/llms.txt", {}).get("status") == 200:
        add(INFO, "llms.txt", f"/llms.txt 200（{files['/llms.txt']['bytes']} 字节）")
    else:
        add(OPTIONAL, "llms.txt", "/llms.txt 不存在（可选文件，不是标准，Google 不用；放了没坏处）",
            "可放一份站点/产品摘要（templates/llms.txt），部分 AI 产品会看")

    # 4. inner pages
    inner = []
    if n_pages > 0:
        html_links = extract_links(bhtml, base)
        targets = pick_inner_pages(html_links, sitemap_urls, n_pages)
        primary = next((b for b in profile_bots if b[1] == "search"), None)
        if primary:
            tok = primary[0]
            ua = f"Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); compatible; {tok}/1.0; +{primary[3]}"
            for u in targets:
                rr = fetch(u, ua, timeout)
                hh = text_of(rr["body"])
                an = analyze_html(hh) if rr["status"] == 200 and hh else {}
                row = {"url": u, "status": rr["status"], "bytes": len(rr["body"]), "h1": len(an.get("h1", [])),
                       "text_len": an.get("text_len", 0), "jsonld_types": an.get("jsonld_types", []),
                       "canonical": bool(an.get("canonical")), "hreflang": len(an.get("hreflangs", [])),
                       "meta_robots": an.get("meta_robots", ""), "error": rr["error"]}
                inner.append(row)
        r["raw"]["inner"] = inner
        for row in inner:
            if row["status"] != 200:
                add(SUGGEST, "内页抽查", f"{row['url']} 用 AI UA 返回 {row['status']}", "确认内页没被 WAF/登录墙 拦；商品页要能匿名打开")
                continue
            is_product = bool(re.search(r"(/products?/|/item/|/dp/|/goods/|/p/)", row["url"], re.I))
            is_category = bool(re.search(r"(/collections?/|/categor|/category/|/shop/?$|/list/)", row["url"], re.I))
            if "noindex" in (row.get("meta_robots") or ""):
                add(SEVERE, "内页抽查", f"{row['url']} 有 noindex", "商品/分类页去掉 noindex（购物车、结账、账户页保留 noindex 是对的）")
            if row["h1"] == 0:
                add(SUGGEST, "内页抽查", f"{row['url']} 原始 HTML 里没有 <h1>", "每页一个 h1（商品名/分类名）")
            if row["text_len"] < 200:
                add(SUGGEST, "内页抽查", f"{row['url']} 原始 HTML 正文只有 {row['text_len']} 字符", "商品描述、规格、FAQ 要出现在 HTML 里（别只放图片或 JS 加载）")
            types = row["jsonld_types"]
            if is_product:
                if not types:
                    add(SUGGEST, "内页抽查", f"{row['url']} 商品页没有 JSON-LD", "加 Product + Offer 结构化数据，含 name/description/image/offers.price/priceCurrency/availability/brand")
                elif not ({"Product", "ProductGroup"} & set(types)):
                    add(OPTIONAL, "内页抽查", f"{row['url']} 商品页 JSON-LD 是 {types}，没有 Product/ProductGroup", "商品页补 Product")
            elif is_category:
                if not types:
                    add(OPTIONAL, "内页抽查", f"{row['url']} 分类页没有 JSON-LD", "可加 CollectionPage / ItemList 结构化数据")
                elif not ({"CollectionPage", "ItemList", "Product"} & set(types)):
                    add(OPTIONAL, "内页抽查", f"{row['url']} 分类页 JSON-LD 是 {types}", "可加 CollectionPage / ItemList")

    # 5. index & manual
    r["raw"]["manual"] = {"index_check": "需人工：Google 搜 site:域名；Bing 搜 site:域名；或 GSC/Bing Webmaster 的网址检查"}

    # ---- summary ----
    sev_count = {s: sum(1 for i in items if i["sev"] == s) for s in (SEVERE, SUGGEST, OPTIONAL, INFO)}
    r["summary"] = sev_count
    return r


def render_report(r):
    L = []
    A = L.append
    A(f"# 外贸独立站 GEO 体检报告 · {r['domain']}")
    A("")
    A(f"- 抓取时间：{r['time']}　检查档位：{r['profile']}　工具：today-geo 系列 `check_crawlability.py`")
    if r.get("fatal"):
        A(f"\n**打不开站点：{r['fatal']}**")
        A("\n排查：域名是否拼错、是否只允许国内/IP 访问、是否被 Cloudflare 拦了数据中心 IP。")
        return "\n".join(L)
    s = r["summary"]
    A(f"- 结论：**严重 {s[SEVERE]} 项** · 建议 {s[SUGGEST]} 项 · 可选 {s[OPTIONAL]} 项 · 通过/信息 {s[INFO]} 项")
    A("")
    A("## 0. 一句话结论")
    A("")
    if s[SEVERE] == 0:
        A("基础可抓性没问题：AI 爬虫能拿到原始 HTML。接下来看「建议」项做加分，然后做人工项（索引检查 + AI 提问验收）。")
    else:
        A("**存在硬伤，先修严重项**，否则后面做内容也白搭：")
        for i in r["items"]:
            if i["sev"] == SEVERE:
                A(f"- 【{i['area']}】{i['text']}")
    A("")

    raw = r["raw"]
    base = raw["baseline"]
    h = raw["html"]
    A("## 1. 基础可达性与首屏")
    A("")
    A("| 检查 | 结果 |")
    A("|---|---|")
    A(f"| 首页状态（浏览器 UA） | {base['status']} |")
    A(f"| TTFB（首字节） | {base['ttfb']:.2f} s |")
    A(f"| HTML 大小 | {base['bytes']/1024:.0f} KB |")
    A(f"| Server / CDN | {(raw['headers'].get('server') or '未暴露')}{'（cf-ray 存在，走 Cloudflare）' if raw['headers'].get('cf-ray') else ''} |")
    A(f"| 技术栈线索 | {(raw.get('powered_by') or '').strip() or '未知'} |")
    A(f"| `<html lang>` | {h.get('lang') or '无'} |")
    A(f"| `<title>` | {(h.get('title') or '缺失')} |")
    A(f"| `<h1>` | {' / '.join(h.get('h1') or []) or '缺失'} |")
    A(f"| 原始 HTML 正文文本量 | {h.get('text_len', 0)} 字符；script {h.get('script_count', 0)} 个；{'疑似 JS 渲染' if h.get('js_only') else '正文直出 OK'} |")
    A(f"| meta robots | {h.get('meta_robots') or '无（默认可索引）'} |")
    A(f"| canonical | {h.get('canonical') or '缺失'} |")
    A(f"| hreflang | {len(h.get('hreflangs') or [])} 条；x-default {'有' if 'x-default' in [x.lower() for x in (h.get('hreflangs') or [])] else '无'} |")
    A(f"| 首页 JSON-LD 类型 | {', '.join(h.get('jsonld_types') or []) or '无'} |")
    A(f"| Open Graph 标签 | {h.get('og', 0)} 个 |")
    A("")

    A("## 2. robots.txt")
    A("")
    rob = raw.get("robots", {})
    A(f"- 状态：{rob.get('status')}　分组：{rob.get('groups', 0)}　Sitemap：{', '.join(rob.get('sitemaps') or []) or '无'}")
    A("")
    A("| 爬虫 UA token | 厂商/产品 | 类型 | robots 判定（根路径 /） | 依据 |")
    A("|---|---|---|---|---|")
    kind_zh = {"search": "搜索/引用", "train": "训练", "token": "控制 token", "user": "用户触发"}
    for x in rob.get("verdicts", []):
        v = {"allow": "✅ 放行", "disallow": "⛔ 被拦"}.get(x["robots"], x["robots"])
        basis = f"{x['from_group']} 组 {x['rule']}" if x["from_group"] else "无 robots.txt"
        if x.get("from_group") == "*":
            basis += "（未单列，走通配）"
        if x["kind"] == "token":
            v = "—（只认 token，不看路径）"
            if x["token"] in ("Google-Extended", "Applebot-Extended"):
                basis = "AI 训练开关：写在 robots 里即生效"
            elif x["token"] == "OAI-AdsBot":
                basis = "OpenAI 广告/商业用途"
            else:
                basis = "网页渲染/浏览类 UA token，按普通爬虫判定"
        A(f"| `{x['token']}` | {x['name']} | {kind_zh.get(x['kind'], x['kind'])} | {v} | {basis} |")
    A("")
    A("> 说明：训练类被拦不算错；搜索/引用类被拦 = 对应 AI 很难引用你。用户触发类 robots 不保证拦得住，要挡只能在 WAF。")
    A("")

    A("## 3. AI 爬虫 UA 实测（拉首页）")
    A("")
    A("| UA token | 类型 | HTTP | TTFB | 字节 | title | h1 | 正文文本 | JSON-LD 类型数 | 判定 |")
    A("|---|---|---|---|---|---|---|---|---|---|")
    for m in raw.get("matrix", []):
        verdict = "⛔ 被拦/没内容" if m["blocked"] else "✅ 能拿到"
        A(f"| `{m['token']}` | {kind_zh.get(m['kind'], m['kind'])} | {m['status']} | {m['ttfb']:.2f}s | {m['bytes']} | {'有' if m['title'] else '无'} | {m['h1']} | {m['text_len']} | {m['jsonld']} | {verdict} |")
    A("")
    waf = raw.get("waf") or []
    A(f"**WAF/CDN 线索**：{', '.join(waf) if waf else '未发现'}；被拦的 UA：{', '.join(raw.get('waf_assessment', {}).get('blocked_tokens', [])) or '无'}")
    A("")
    A("> 若浏览器 UA 200 而某 AI UA 403/429/503：优先查 Cloudflare（Bots / AI Crawl Control / WAF 自定义规则）、Sucuri、主机商 ModSecurity，见 `references/platforms.md`。")
    A("")

    A("## 4. 文件与结构化数据")
    A("")
    A("| 文件/项 | 状态 | 说明 |")
    A("|---|---|---|")
    for path, meta in raw.get("files", {}).items():
        extra = ""
        if meta.get("loc_count") is not None:
            extra = f"{'索引型 ' if meta.get('is_index') else ''}{meta.get('loc_count')} 条 URL；hreflang {meta.get('hreflang_links', 0)} 条"
        A(f"| `{path}` | {meta['status']} | {extra or (str(meta['bytes']) + ' 字节' if meta['status'] == 200 else '')} |")
    A("")
    A(f"- 首页 JSON-LD：{', '.join(h.get('jsonld_types') or []) or '无'}")
    A(f"- canonical：{'有' if h.get('canonical') else '无'}；hreflang：{len(h.get('hreflangs') or [])} 条")
    A("")

    inner = raw.get("inner") or []
    if inner:
        A("## 5. 内页抽查（商品/分类页）")
        A("")
        A("| 页面 | HTTP | 字节 | h1 | 正文文本 | meta robots | canonical | hreflang | JSON-LD 类型 |")
        A("|---|---|---|---|---|---|---|---|---|")
        for row in inner:
            A(f"| {row['url']} | {row['status']} | {row['bytes']} | {row['h1']} | {row['text_len']} | {row['meta_robots'] or '无'} | {'有' if row['canonical'] else '无'} | {row['hreflang']} | {', '.join(row['jsonld_types']) or '无'} |")
        A("")

    dom = urllib.parse.urlsplit(r["domain"]).netloc
    A("## 6. 需人工核实（脚本不代做）")
    A("")
    manual = []
    if r["profile"] == "cn":
        manual.append(f"**是否已被搜索引擎索引**：浏览器里搜 `site:{dom}`（百度、360 各一次）；有结果记「已收录（约 N 条）」，无结果 → 到百度搜索资源平台 / 360 站长平台提交 sitemap 并做抓取诊断。")
    elif r["profile"] == "global":
        manual.append(f"**是否已被 Google / Bing 索引**：浏览器里搜 `site:{dom}`（Google 与 Bing 各一次）；有结果记「已收录（约 N 条）」，无结果 → 到 Google Search Console / Bing Webmaster Tools 提交 sitemap 并做网址检查。")
    else:
        manual.append(f"**是否已被搜索引擎索引**：浏览器里搜 `site:{dom}`（Google、Bing、百度、360 各一次）；有结果记「已收录（约 N 条）」，无结果 → 到对应站长平台提交 sitemap 并做网址检查。")
    if r["profile"] in ("global", "all"):
        manual.append("**国外官方站长入口**（用你的账号登录）：Google Search Console（提交 sitemap + URL 检查）；Bing Webmaster Tools（提交 sitemap + URL 提交 + 可开 IndexNow）；Cloudflare 后台看 Bots / AI Crawl Control 是否放行了搜索类爬虫。")
    if r["profile"] in ("cn", "all"):
        manual.append("**国内官方站长入口**（用你的账号登录）：头条搜索站长平台（豆包/头条，提交 sitemap + 文件验证）；百度搜索资源平台（普通收录 + sitemap）；360 站长平台；神马站长平台（夸克）；搜狗站长平台；Kimi 未见提交入口（只有爬虫说明页）。能否抓取、收录速度以各平台后台为准。")
    manual.append("**服务器日志**：上线 7 天后看有没有上述 UA 的 200 请求（CDN 后台一般能按 UA 过滤）。")
    if r["profile"] == "cn":
        manual.append("**AI 提问验收**：按 `templates/acceptance-questions-cn.md` 的四问，在豆包 / DeepSeek（开联网）/ 元宝 / Kimi / 文心 / 通义（或夸克）里问一遍，记录是否被提到或引用。")
    elif r["profile"] == "global":
        manual.append("**AI 提问验收**：按 `templates/acceptance-questions.md` 的四问，在 ChatGPT（搜索）/ Perplexity / Claude / Copilot / Google AI 概览 里问一遍，记录是否被提到或引用。")
    else:
        manual.append("**AI 提问验收**：用中英文两套四问，分别在 ChatGPT / Perplexity / Claude / Copilot / Google AI 概览 和 豆包 / DeepSeek / 元宝 / Kimi / 文心 / 通义 里问一遍并记录。")
    for n, t in enumerate(manual, 1):
        A(f"{n}. {t}")
    A("")

    A("## 7. 优化清单（按优先级）")
    A("")
    for sev in (SEVERE, SUGGEST, OPTIONAL):
        rows = [i for i in r["items"] if i["sev"] == sev]
        if not rows:
            continue
        A(f"### {sev}（{len(rows)}）")
        A("")
        for i in rows:
            t = f"- **[{i['area']}]** {i['text']}"
            if i.get("fix"):
                t += f"\n  - 怎么做：{i['fix']}"
            A(t)
        A("")
    A("### 已通过 / 信息")
    A("")
    for i in r["items"]:
        if i["sev"] == INFO:
            A(f"- [{i['area']}] {i['text']}")
    A("")
    A("---")
    A("")
    A(f"*报告由 `check_crawlability.py` 生成于 {r['time']}。抓取结果会随 CDN 缓存、地区线路变化；UA 名单与各厂商政策核对日期 2026-12-29（见 references/）。本脚本不登录站长后台、不抓搜索页，所以「是否已被索引」需人工核对。*")
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser(description="外贸独立站 AI 搜索优化（GEO）体检脚本", add_help=True)
    ap.add_argument("domain", nargs="?", help="域名或网址，如 example.com 或 https://example.com")
    ap.add_argument("--profile", choices=["global", "cn", "all"], default=DEFAULT_PROFILE)
    ap.add_argument("--pages", type=int, default=2)
    ap.add_argument("--timeout", type=float, default=15)
    ap.add_argument("--out")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--strict", action="store_true")
    if len(sys.argv) == 1:
        print(__doc__)
        sys.exit(2)
    a = ap.parse_args()
    if not a.domain:
        print(__doc__)
        sys.exit(2)
    r = audit(a.domain, a.profile, a.pages, a.timeout)
    rep = render_report(r)
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(rep + "\n")
        if not a.json:
            print(f"报告已写入 {a.out}")
    elif not a.json:
        print(rep)
    if a.json:
        # --json：stdout 只输出纯净 JSON（报告写 --out 或不用）；不混 markdown
        slim = {k: r.get(k) for k in ("domain", "time", "profile", "summary", "items", "fatal")}
        slim["raw"] = r.get("raw", {})
        print(json.dumps(slim, ensure_ascii=False, indent=2, default=str))
    if r.get("fatal"):
        sys.exit(3)
    if a.strict and r["summary"][SEVERE] > 0:
        sys.exit(1)
    sys.exit(0)


if __name__ == "__main__":
    main()
