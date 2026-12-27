#!/usr/bin/env bash
# Creates an MCP access policy the way a person does in Langfuse's web UI: types the word
# "search" into the Tools field and either presses Enter or clicks away, then assigns the
# policy to one gateway key and saves it. Needs agent-browser (https://github.com/vercel-labs/agent-browser).
# Usage: ui_check.sh POLICY_NAME KEY_NAME enter|blur
set -euo pipefail
POLICY="$1"; KEY="$2"; MODE="$3"
WEB="${WEB_URL:-http://localhost:3000}"
ORG="${LANGFUSE_INIT_ORG_ID:-check-org}"
AB=(agent-browser --session lfmcpcheck)

ref() { # first ref whose snapshot line matches $1 (extended regex); $2 = "last" for the last match
  local lines; lines=$("${AB[@]}" snapshot -i | grep -E "$1" || true)
  [ "${2:-}" = last ] && lines=$(echo "$lines" | tail -1) || lines=$(echo "$lines" | head -1)
  [ -n "$lines" ] || { echo "ui_check: nothing matches $1" >&2; "${AB[@]}" snapshot -i >&2; exit 1; }
  echo "$lines" | sed -E 's/.*ref=(e[0-9]+).*/@\1/'
}

signed_in() { "${AB[@]}" eval 'fetch("/api/auth/session").then(r=>r.json()).then(j=>!!(j&&j.user))' 2>/dev/null | grep -q true; }
"${AB[@]}" open "$WEB/auth/sign-in" >/dev/null
"${AB[@]}" wait 1500 >/dev/null
if ! signed_in; then
  "${AB[@]}" open "$WEB/auth/sign-in" >/dev/null
  "${AB[@]}" wait --text "Sign in to your account" --timeout 30000 >/dev/null
  "${AB[@]}" fill "$(ref 'textbox "Email"')" "${LANGFUSE_INIT_USER_EMAIL:-check@example.com}" >/dev/null
  "${AB[@]}" fill "$(ref 'textbox "Password')" "${LANGFUSE_INIT_USER_PASSWORD:-check-password-123}" >/dev/null
  "${AB[@]}" click "$(ref 'button "Sign in"')" >/dev/null
  for _ in $(seq 1 30); do signed_in && break; "${AB[@]}" wait 1000 >/dev/null; done
  signed_in || { echo "ui_check: sign-in failed" >&2; exit 1; }
fi
for attempt in 1 2 3; do
  "${AB[@]}" open "$WEB/organization/$ORG/ai-gateway/mcp?tab=policies" >/dev/null
  "${AB[@]}" wait --text "Add policy" --timeout 30000 >/dev/null 2>&1 && break
  echo "ui_check: policies page not ready (attempt $attempt): $("${AB[@]}" get url)" >&2
done
"${AB[@]}" click "$(ref 'button "Add policy"')" >/dev/null
"${AB[@]}" wait --text "Add access policy" --timeout 10000 >/dev/null
"${AB[@]}" fill "$(ref 'textbox "Name"')" "$POLICY" >/dev/null
TOOLS=$(ref 'combobox "Tools"')
# Record which suggestion is highlighted while the word is typed and the tool lists load.
"${AB[@]}" eval 'window.__sel=[];window.__t0=performance.now();window.__iv=setInterval(()=>{const o=[...document.querySelectorAll("[role=option]")];const s=o.find(e=>e.getAttribute("aria-selected")==="true");const v="first="+(o[0]?o[0].textContent.trim():"-")+" ; highlighted="+(s?s.textContent.trim():"-");const l=window.__sel[window.__sel.length-1];if(!l||l.v!==v)window.__sel.push({t:Math.round(performance.now()-window.__t0),v})},25);1' >/dev/null
"${AB[@]}" click "$TOOLS" >/dev/null
"${AB[@]}" type "$TOOLS" "search" >/dev/null
"${AB[@]}" wait --text 'Tool name contains' --timeout 10000 >/dev/null
SUGGESTIONS=$("${AB[@]}" snapshot -i | grep -E '^ *- option' | sed -E 's/ \[.*//; s/^ *- option //' | head -12 | paste -sd'|' -)
HIGHLIGHTED=$("${AB[@]}" eval 'clearInterval(window.__iv);window.__sel.map(x=>x.t+"ms "+x.v).join(" || ")')
if [ "$MODE" = enter ]; then
  "${AB[@]}" press Enter >/dev/null
else
  "${AB[@]}" click "$(ref 'heading "Add access policy"')" >/dev/null
fi
"${AB[@]}" wait 500 >/dev/null
# After Enter the suggestions list stays open over "Applies to"; Escape closes only that list.
[ "$MODE" = enter ] && "${AB[@]}" press Escape >/dev/null && "${AB[@]}" wait 300 >/dev/null
CHIPS=$("${AB[@]}" snapshot -i | grep -E 'button "Edit ' | sed -E 's/.*button "Edit (.*)" \[.*/\1/' | paste -sd'|' -)
"${AB[@]}" snapshot -i | grep -q 'dialog "Add access policy"' || { echo "ui_check: dialog closed" >&2; exit 1; }
APPLIES=$(ref 'combobox "Applies to"')
"${AB[@]}" click "$APPLIES" >/dev/null
"${AB[@]}" type "$APPLIES" "$KEY" >/dev/null
"${AB[@]}" wait 1500 >/dev/null
"${AB[@]}" click "$(ref "option \"$KEY")" >/dev/null
"${AB[@]}" click "$(ref 'heading "Add access policy"')" >/dev/null
"${AB[@]}" screenshot "${UI_SHOT:-/tmp/ui_check_$POLICY.png}" >/dev/null 2>&1 || true
"${AB[@]}" click "$(ref 'button "Add policy"' last)" >/dev/null
"${AB[@]}" wait 2000 >/dev/null
echo "highlighted_while_typing=$HIGHLIGHTED"
echo "chips_after_$MODE=$CHIPS"
echo "suggestions_after_typing_search=$SUGGESTIONS"

