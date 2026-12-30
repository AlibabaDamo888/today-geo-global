#!/usr/bin/env bash
# curl 自检：用各家 AI UA 拉首页（可选再拉一个商品页），确认「状态码、h1、JSON-LD」在原始 HTML 里。
# 用法：bash curl-selfcheck.sh https://yourstore.com/ [https://yourstore.com/products/xxx]
# 注：UA 串里只保证 token（OAI-SearchBot 等）正确，完整串以官方文档为准（见 references/vendors.md）
BASE="${1:?用法: bash curl-selfcheck.sh https://yourstore.com/ [内页URL]}"
BASE="${BASE%/}"
PAGE="${2:-}"
echo "== $BASE =="
for f in /robots.txt /sitemap.xml /llms.txt; do
  code=$(curl -s -o /dev/null -L -w "%{http_code}" "$BASE$f"); echo "GET $f -> $code"
done
UAS=(
  "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); compatible; OAI-SearchBot/1.0; +https://openai.com/searchbot"
  "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); compatible; GPTBot/1.1; +https://openai.com/gptbot"
  "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); compatible; Claude-SearchBot/1.0"
  "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); compatible; PerplexityBot/1.0; +https://perplexity.ai/perplexitybot"
  "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)"
  "Mozilla/5.0 (compatible; bingbot/2.0; +http://www.bing.com/bingbot.htm)"
)
check() {
  local url="$1"
  for ua in "${UAS[@]}"; do
    name=$(echo "$ua" | grep -o -E "OAI-SearchBot|GPTBot|Claude-SearchBot|PerplexityBot|Googlebot|bingbot" | head -1)
    html=$(curl -s -L --max-time 20 -A "$ua" "$url")
    code=$(curl -s -o /dev/null -L --max-time 20 -A "$ua" -w "%{http_code}" "$url")
    h1=$(printf '%s' "$html" | grep -c -i "<h1")
    ld=$(printf '%s' "$html" | grep -c "application/ld+json")
    echo "$name: HTTP $code | h1=$h1 | jsonld=$ld"
    [ "$code" != "200" ] && echo "  !! 非 200：可能被 Cloudflare/WAF 按 UA 拦，或页面需登录/不存在"
    [ "$h1" -eq 0 ] && echo "  !! 原始 HTML 没有 <h1>：正文可能靠 JS 渲染，AI 爬虫读不到 → 改服务端渲染/静态 HTML"
  done
}
check "$BASE/"
if [ -n "$PAGE" ]; then echo "-- 内页: $PAGE"; check "$PAGE"; fi
