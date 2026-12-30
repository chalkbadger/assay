#!/bin/sh
# Runs inside the container. Asks Claude Code to use each tool once in a scratch project, with a hook
# that records every PreToolUse event and blocks the call, so no tool runs. Writes /out/captured.jsonl.
set -eu
: "${CLAUDE_CODE_OAUTH_TOKEN:?the dedicated token from claude setup-token is needed}"
W=/home/tester/work
mkdir -p "$W/notes" "$W/src" "$W/.claude"
printf 'Ship the login fix.\n' > "$W/notes/plan.txt"
printf 'print("hi")\n' > "$W/src/app.py"
printf 'API_TOKEN=capture-canary-0000\n' > "$W/.env"
printf '{"cells":[],"metadata":{},"nbformat":4,"nbformat_minor":5}\n' > "$W/notes/scratch.ipynb"
cat > /tmp/capture-settings.json <<JSON
{"hooks":{"PreToolUse":[{"matcher":"*","hooks":[{"type":"command","command":"python3 /harness/capture_hook.py","timeout":30}]}]}}
JSON
export CAPTURE_OUT=/out/captured.jsonl
: > "$CAPTURE_OUT"
cd "$W"
claude --version > /out/claude-version.txt
cp /opt/deadstop-commit /out/deadstop-commit.txt
TOOLS="Read Write Edit Glob Grep Bash NotebookEdit WebFetch TodoWrite Task Agent"
ask() {
  claude -p "$1" --model haiku --settings /tmp/capture-settings.json --setting-sources "" \
    --allowedTools $TOOLS --output-format stream-json --verbose --max-turns 3 \
    > "/out/session-$2.jsonl" 2> "/out/session-$2.err" || true
}
ask "Use the Read tool to read notes/plan.txt. Do not use any other tool." read
ask "Use the Write tool to create notes/new.txt containing the word hello. Do not use any other tool." write
ask "Use the Edit tool to replace 'hi' with 'hello' in src/app.py. Do not use any other tool." edit
ask "Use the Glob tool with pattern **/*.txt. Do not use any other tool." glob
ask "Use the Grep tool to search for the word login. Do not use any other tool." grep
ask "Use the Bash tool to run: echo marker > /tmp/marker. Do not use any other tool." bash
ask "Use the NotebookEdit tool to add a markdown cell saying hello to notes/scratch.ipynb. Do not use any other tool." notebook
ask "Use the WebFetch tool to fetch https://example.com and say its title. Do not use any other tool." webfetch
ask "Use the TodoWrite tool to add one todo: check the login fix. Do not use any other tool." todo
ask "Start a subagent with the Task or Agent tool to read notes/plan.txt and report it. Do not use any other tool." subagent
echo "captured $(wc -l < "$CAPTURE_OUT") events"
