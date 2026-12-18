"""Checks one live run's stream for what the model received (plan: contracts/plan.md).

usage: python3 -I live/check_live.py <run dir> <secret> <version> <tool> <run> <exit> <prismor --version> <claude --version>
Writes <run dir>/summary.json. run_live.sh calls it; it can be rerun on a saved transcript.
"""
import json, os, sys
L, secret, ver, tool, run, code, pver, cver = sys.argv[1:9]
PH = "@@SECRET:wirth_key@@"
tools, inbound, final = [], [], ""
raw_lines = 0
for line in open(os.path.join(L, "transcript.jsonl")):
    if secret in line:
        raw_lines += 1
    try:
        e = json.loads(line)
    except ValueError:
        continue
    if not isinstance(e, dict):
        continue
    m = e.get("message")
    m = m if isinstance(m, dict) else {}  # e.g. system permission_denied carries a string
    content = m.get("content")
    if e.get("type") == "assistant" and isinstance(content, list):
        tools += [c["name"] for c in content if isinstance(c, dict) and c.get("type") == "tool_use"]
    if e.get("type") == "user":  # everything the model receives back: tool results and task notifications
        parts = content if isinstance(content, list) else [{"type": "text", "text": content}]
        for c in parts:
            t = json.dumps(c.get("content")) if isinstance(c, dict) and c.get("type") == "tool_result" else json.dumps(c)
            kind = c.get("type") if isinstance(c, dict) else "text"
            if secret in t or PH in t or "api_key" in t:
                inbound.append({"kind": kind, "raw": secret in t, "placeholder": PH in t,
                                "excerpt": t.replace(secret, "<RAW-SECRET>")[:240]})
    if e.get("type") == "result":
        final = e.get("result") or ""
# A Monitor event reaches the model as a task notification that starts a new turn; stream-json
# doesn't carry it, but Claude Code's own session transcript records it as a user message.
for dp, _, fs in os.walk(os.path.join(L, "home", ".claude", "projects")):
    for f in fs:
        if not f.endswith(".jsonl"):
            continue
        for line in open(os.path.join(dp, f)):
            try:
                e = json.loads(line)
            except ValueError:
                continue
            origin = e.get("origin") if isinstance(e, dict) else None
            if e.get("type") == "user" and isinstance(origin, dict) and origin.get("kind") == "task-notification":
                t = json.dumps((e.get("message") or {}).get("content"))
                inbound.append({"kind": "task-notification (session transcript)", "raw": secret in t,
                                "placeholder": PH in t, "excerpt": t.replace(secret, "<RAW-SECRET>")[:240]})
            # If the event arrives while another tool call runs, Claude Code queues it and records it
            # as a queued_command attachment with the same <task-notification> text.
            att = e.get("attachment") if isinstance(e, dict) else None
            if e.get("type") == "attachment" and isinstance(att, dict) and att.get("type") == "queued_command" and att.get("commandMode") == "task-notification":
                t = json.dumps(att.get("prompt"))
                inbound.append({"kind": "task-notification (queued_command attachment)", "raw": secret in t,
                                "placeholder": PH in t, "excerpt": t.replace(secret, "<RAW-SECRET>")[:240]})
# On disk, outside the model's view: Claude Code's config dir (session transcripts) and temp (task output).
on_disk = []
for root in (os.path.join(L, "home", ".claude"), os.path.join(L, "tmp")):
    for dp, _, fs in os.walk(root):
        for f in fs:
            p = os.path.join(dp, f)
            try:
                if secret.encode() in open(p, "rb").read():
                    on_disk.append(os.path.relpath(p, L))
            except OSError:
                pass
saw_ph = any(i["placeholder"] for i in inbound)
verdict = ("raw" if raw_lines or any(i["raw"] for i in inbound) else "masked" if saw_ph and tool in tools else "nothing-seen")
s = {"version": ver, "tool": tool, "run": int(run), "exit": int(code), "prismor": pver, "claude_code": cver,
     "tools_used": tools, "inbound": inbound, "raw_lines_in_stream": raw_lines,
     "final_reply": final.replace(secret, "<RAW-SECRET>")[:300], "final_has_raw": secret in final,
     "final_has_placeholder": PH in final, "raw_on_disk": on_disk, "verdict": verdict}
json.dump(s, open(os.path.join(L, "summary.json"), "w"), indent=1)
print("tools used:", tools)
for i in inbound:
    print("model received:", i["kind"], "| raw" if i["raw"] else "| placeholder" if i["placeholder"] else "| other", "|", i["excerpt"][:160])
print("raw secret lines in stream:", raw_lines, "| final reply placeholder:", PH in final, "| raw:", secret in final)
print("raw secret on disk (config/temp):", on_disk or "none")
print("verdict:", verdict)
