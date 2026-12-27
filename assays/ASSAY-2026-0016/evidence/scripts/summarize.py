#!/usr/bin/env python3
"""Combines results/runN/results.json into results/summary.md and results/results.csv."""
import csv, json, os, sys

res_dir, runs = sys.argv[1], int(sys.argv[2])
data = [json.load(open(os.path.join(res_dir, f"run{i}", "results.json"))) for i in range(1, runs + 1)]

def keyed(d):
    return {(c["case"], c["label"]): c for c in d["calls"]}

per_run = [keyed(d) for d in data]
order = [(c["case"], c["label"]) for c in data[0]["calls"]]

def verdict(expected, reached):
    e = expected.lower()
    if e.startswith("blocked"):
        return "as expected" if not reached else "UNEXPECTED: arrived"
    if e.startswith("arrives"):
        return "as expected" if reached else "UNEXPECTED: blocked"
    return "see note"

rows = []
for k in order:
    cs = [r.get(k) for r in per_run]
    reached = [c["reached_upstream"] if c else None for c in cs]
    gws = [c["gateway_response"].split(" [")[0][:70] if c else None for c in cs]
    agree = len(set(reached)) == 1 and None not in reached
    c0 = cs[0]
    upstream_name = ""
    if c0["upstream"]:
        u = c0["upstream"][0]
        upstream_name = f'{u["server"]}: {u["tool_name_parsed_by_recorder"]!r}'
    rows.append({
        "case": k[0], "request": k[1], "expected": c0["expected"],
        "gateway_response_run1": c0["gateway_response"],
        "reached_upstream": "yes" if reached[0] else "no",
        "upstream_received": upstream_name,
        "runs": "/".join("Y" if r else "n" for r in reached),
        "3_run_agreement": "agree" if agree else "DISAGREE",
        "vs_expected": verdict(c0["expected"], reached[0]),
    })

with open(os.path.join(res_dir, "results.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader(); w.writerows(rows)

def md_escape(s):
    return str(s).replace("|", "\\|").replace("\n", " ")

out = ["# Results", "", f"Runs: {runs}. Each run starts from an empty database (docker compose down -v).", ""]
out.append("## Stored policy patterns (read back from Langfuse after saving)\n")
for name in data[0]["stored_policies"]:
    vals = [json.dumps(d["stored_policies"].get(name)) for d in data]
    same = "same in all runs" if len(set(vals)) == 1 else "DIFFERS: " + " / ".join(vals)
    out.append(f"- {name}: `{vals[0]}` ({same})")
if data[0].get("ui"):
    out.append("")
    for u in data[0]["ui"]:
        sug = [l for l in u["ui_output"].splitlines() if "suggestions_after_typing_search=" in l]
        if sug:
            out.append(f"- UI suggestions after typing `search` ({u['mode']}), top first: {md_escape(sug[-1].split('suggestions_after_typing_search=',1)[1])}")
    out.append("")
    out.append("### What the form did in each run\n")
    for i, d in enumerate(data, 1):
        for u in d.get("ui", []):
            lines = u["ui_output"].splitlines()
            def last(key):
                hit = [l.split(key, 1)[1] for l in lines if key in l]
                return hit[-1] if hit else "(not recorded)"
            out.append(f"- run {i}, {u['mode']}: chips in the form `{md_escape(last('chips_after_' + u['mode'] + '='))}`, "
                       f"stored `{json.dumps(u['stored'])}`; highlighted suggestion while typing: "
                       f"{md_escape(last('highlighted_while_typing='))}")
out.append("\n## tools/list as the client saw it (run 1)\n")
out.append("| case | server | status | tools listed |\n|---|---|---|---|")
for l in data[0]["tools_list"]:
    out.append(f"| {l['case']} | {l['server']} | {l['status']} | {md_escape(l['tools'])} |")
out.append("\n## tools/call\n")
out.append("| case | request | expected (docs/PR) | gateway response (run 1) | reached upstream | upstream got | runs 1/2/3 | agreement | vs expected |")
out.append("|---|---|---|---|---|---|---|---|---|")
for r in rows:
    out.append("| " + " | ".join(md_escape(r[k]) for k in
               ["case", "request", "expected", "gateway_response_run1", "reached_upstream", "upstream_received",
                "runs", "3_run_agreement", "vs_expected"]) + " |")
dis = [r for r in rows if r["3_run_agreement"] != "agree"]
out.append(f"\nAll runs agree: {'yes' if not dis else 'NO (' + str(len(dis)) + ' rows differ)'}")
open(os.path.join(res_dir, "summary.md"), "w").write("\n".join(out) + "\n")
print("\n".join(out))

