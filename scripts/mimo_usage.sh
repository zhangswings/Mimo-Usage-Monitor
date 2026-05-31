#!/usr/bin/env bash
# Xiaomi MIMO Token Usage Checker
# Usage: ./mimo_usage.sh [--threshold 80] [--json]

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
COOKIE_FILE="${SCRIPT_DIR}/../.mimo_cookies"
API_URL="https://platform.xiaomimimo.com/api/v1/tokenPlan/usage"
THRESHOLD=80
JSON_ONLY=false

while [[ $# -gt 0 ]]; do
  case "$1" in
    --threshold) THRESHOLD="$2"; shift 2 ;;
    --json)      JSON_ONLY=true; shift ;;
    -h|--help)
      echo "Usage: $0 [--threshold N] [--json]"
      echo "  --threshold N  Alert threshold percent (default: 80)"
      echo "  --json         Output raw JSON only"
      exit 0 ;;
    *) echo "Unknown option: $1"; exit 1 ;;
  esac
done

if [[ ! -f "$COOKIE_FILE" ]]; then
  cat > "$COOKIE_FILE" << 'TMPL'
# 请将此行替换为你的浏览器 Cookie（从 platform.xiaomimimo.com 获取）
# 格式: serviceToken=xxx; userId=xxx; api-platform_serviceToken=xxx; ...
TMPL
  echo "Cookie file not found, created template: $COOKIE_FILE"
  echo "Please edit this file and paste your browser cookies (single line, semicolon-separated)."
  echo "Steps:"
  echo "  1. Open https://platform.xiaomimimo.com in your browser"
  echo "  2. Log in to your account"
  echo "  3. Open DevTools (F12) → Application → Cookies"
  echo "  4. Copy all cookies and paste into the file above"
  exit 1
fi

COOKIES="$(cat "$COOKIE_FILE")"
if [[ "$COOKIES" == \#* ]]; then
  echo "Cookie file is still a template: $COOKIE_FILE"
  echo "Please edit this file and paste your browser cookies."
  exit 1
fi

RESPONSE=$(curl -s -w '\n__HTTP_STATUS__%{http_code}' "$API_URL" \
  -H 'accept: */*' \
  -H 'accept-language: zh' \
  -H 'content-type: application/json' \
  -b "$COOKIES" \
  -H "referer: https://platform.xiaomimimo.com/console/plan-manage?userId=87122338" \
  -H 'user-agent: Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/147.0.0.0 Safari/537.36' \
  -H 'x-timezone: Asia/Shanghai') || {
    echo "Error: curl failed. Check network connectivity."
    exit 1
  }

HTTP_STATUS=$(echo "$RESPONSE" | grep -o '__HTTP_STATUS__[0-9]*' | grep -o '[0-9]*')
BODY=$(echo "$RESPONSE" | sed '/__HTTP_STATUS__/d')

if [[ "$HTTP_STATUS" != "200" ]]; then
  echo "Error: HTTP $HTTP_STATUS. Your cookies may have expired."
  exit 1
fi

CODE=$(echo "$BODY" | jq -r '.code // empty' 2>/dev/null)
if [[ "$CODE" != "0" ]]; then
  MSG=$(echo "$BODY" | jq -r '.message // "unknown error"')
  echo "Error: API code $CODE — $MSG"
  echo "Update cookies in: $COOKIE_FILE"
  exit 1
fi

if $JSON_ONLY; then
  echo "$BODY" | jq .
  exit 0
fi

MONTH_PCT=$(echo "$BODY" | jq -r '.data.monthUsage.percent')
MONTH_USED=$(echo "$BODY" | jq -r '.data.monthUsage.items[0].used')
MONTH_LIMIT=$(echo "$BODY" | jq -r '.data.monthUsage.items[0].limit')

PLAN_PCT=$(echo "$BODY" | jq -r '.data.usage.percent')
PLAN_USED=$(echo "$BODY" | jq -r '.data.usage.items[0].used')
PLAN_LIMIT=$(echo "$BODY" | jq -r '.data.usage.items[0].limit')

fmt_tokens() {
  local n=$1
  if (( n >= 1000000000 )); then
    printf "%.2fB" "$(echo "scale=4; $n / 1000000000" | bc)"
  elif (( n >= 1000000 )); then
    printf "%.2fM" "$(echo "scale=4; $n / 1000000" | bc)"
  elif (( n >= 1000 )); then
    printf "%.2fK" "$(echo "scale=4; $n / 1000" | bc)"
  else
    echo "$n"
  fi
}

MONTH_INT=${MONTH_PCT%.*}
PLAN_INT=${PLAN_PCT%.*}

if (( MONTH_INT >= 80 )); then C_MONTH="\033[31m"
elif (( MONTH_INT >= 60 )); then C_MONTH="\033[33m"
else C_MONTH="\033[32m"; fi

if (( PLAN_INT >= 80 )); then C_PLAN="\033[31m"
elif (( PLAN_INT >= 60 )); then C_PLAN="\033[33m"
else C_PLAN="\033[32m"; fi

RST="\033[0m"

bar() {
  local pct=$1
  local filled=$(( pct / 5 ))
  local empty=$(( 20 - filled ))
  local b=""
  for ((i=0; i<filled; i++)); do b+="█"; done
  for ((i=0; i<empty; i++)); do b+="░"; done
  echo "$b"
}

echo ""
echo "  Xiaomi MIMO Token Usage"
echo "  ───────────────────────────────────────"
printf "  Monthly:  ${C_MONTH}%5.1f%%${RST}  %s  %s / %s\n" \
  "$(echo "$MONTH_PCT * 100" | bc)" "$(bar "$MONTH_INT")" \
  "$(fmt_tokens "$MONTH_USED")" "$(fmt_tokens "$MONTH_LIMIT")"
printf "  Plan:     ${C_PLAN}%5.1f%%${RST}  %s  %s / %s\n" \
  "$(echo "$PLAN_PCT * 100" | bc)" "$(bar "$PLAN_INT")" \
  "$(fmt_tokens "$PLAN_USED")" "$(fmt_tokens "$PLAN_LIMIT")"
echo ""

MONTH_INT=${MONTH_PCT%.*}
if (( MONTH_INT >= THRESHOLD )); then
  printf "  \033[31m⚠  Monthly usage exceeds %d%%!\033[0m\n" "$THRESHOLD"
  exit 2
fi

exit 0
