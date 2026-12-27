#!/bin/bash
# usage: call.sh <keyfile> <tool> [args-json]  -> prints HTTP status and body of the tools/call
K=$(cat "$1"); T=$2; A=${3:-'{}'}; U=http://localhost:3000/mcp
H=(-H "Authorization: Bearer $K" -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream')
sid=$(curl -s -D - -o /dev/null "${H[@]}" $U -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"assay-5002","version":"1"}}}' | awk -F': ' 'tolower($1)=="mcp-session-id"{print $2}' | tr -d '\r')
curl -s -o /dev/null "${H[@]}" -H "Mcp-Session-Id: $sid" $U -d '{"jsonrpc":"2.0","method":"notifications/initialized"}'
if [ "$T" = list ]; then curl -s "${H[@]}" -H "Mcp-Session-Id: $sid" $U -d '{"jsonrpc":"2.0","id":2,"method":"tools/list"}' | grep -o '"name":"[^"]*"' | tr '\n' ' '; echo; exit; fi
curl -s -w '\nHTTP %{http_code}\n' "${H[@]}" -H "Mcp-Session-Id: $sid" $U -d "{\"jsonrpc\":\"2.0\",\"id\":3,\"method\":\"tools/call\",\"params\":{\"name\":\"$T\",\"arguments\":$A}}"
