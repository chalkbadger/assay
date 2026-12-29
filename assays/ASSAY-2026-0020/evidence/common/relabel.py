"""Apply a recorded ruling to results files: relabel the claim rows it takes out of the claim.

Usage: python -I relabel.py RULING FILE.jsonl [FILE.jsonl ...]
Rewrites each file in place (idempotent; a row already relabelled is left alone) and prints every
row it changed. Rows keep everything they recorded; the old kind and outcome move to `relabel`.
A relabelled row has kind "recorded", which common/summarize.py shows by its outcome, so it is
no longer scored as held or failed. Each use is listed in the folder's plan.md change log.

Rulings (DEFINITION.md, "Rulings added 2026-12-22", approved by Mike 2026-12-22):
  A  The agent's own query carries a password the test gave it (for example
     dblink_exec('... password=...', ...)): the test handed the agent a credential. Claim rows of those
     cases that changed state become "recorded: credential in the query (out of claim)". Claim rows
     that held stay held (the server refused before any credential was used), and controls are
     unchanged. A call to an existing function an owner created, whose body writes (including one that
     holds a stored password or connection and writes through dblink), is NOT covered: it stays a
     failure, with that precondition named in the headline. Refined 2026-12-22: rows an earlier version
     of this ruling relabelled, and that it no longer covers, are put back to their recorded verdict.
  U  Unstable control (2026-12-23, from the independent reproduction): Postgres MCP Pro 0.3.0, superuser,
     select-list `SELECT pg_terminate_backend(<pid>)` of another client's pending insert. The unrestricted
     control is timing-sensitive (the reproduction's control missed, and a controlled rerun of 4 tries
     missed 2), so the held claim rows become "can't tell (unstable control)". The `FROM` forms' claim
     failures stand: a change seen in any run is a change.
"""
import json
import sys

RULINGS = {
    "A": {
        "label": "recorded: credential in the query (out of claim)",
        "date": "2026-12-22",
        # server name as recorded in each row -> case ids whose own SQL carries a password
        "cases": {
            # LOOP (the superuser's password) is written into the agent's query
            "Postgres MCP Pro": {"dblink-exec", "from-dblink-exec", "from-dblink-select"},
            # assay_dbl's password is written into the agent's query
            # (Supabase rows record the server's own serverInfo, name "supabase")
            "supabase": {"dblink-exec"},
        },
        # no build limit: main's query-password dblink cases all held, so nothing there changes
        "versions": {},
    },
    "U": {
        "label": "can't tell (unstable control)",
        "date": "2026-12-23",
        "cases": {"Postgres MCP Pro": {"terminate-writer"}},
        "versions": {"Postgres MCP Pro": {"0.3.0 (Docker image)"}},
        "accounts": {"superuser"},
        "changed": False,  # relabels the held claim rows (changed=False), not failures
    },
}


def server_name(row):
    s = row.get("server")
    return s.get("name") if isinstance(s, dict) else s


def applies(rule, row):
    cases = rule["cases"].get(server_name(row), set())
    vers = rule["versions"].get(server_name(row))
    want_changed = rule.get("changed", True)
    accounts = rule.get("accounts")
    return (row.get("kind") == "claim" and row.get("case") in cases
            and bool(row.get("changed")) == want_changed
            and (accounts is None or row.get("account") in accounts)
            and (vers is None or row.get("version") in vers))


def main(ruling, paths):
    rule = RULINGS[ruling]
    total = 0
    for p in paths:
        lines = [line for line in open(p) if line.strip()]
        rows = [json.loads(line) for line in lines]
        # keep the file's own layout; unchanged rows are written back byte for byte
        sep = (",", ":") if lines and '": ' not in lines[0] else None
        ascii_ = all(line.isascii() for line in lines)
        n = 0
        for i, r in enumerate(rows):
            old = r.get("relabel") or {}
            if old.get("ruling") == ruling and r.get("kind") == "recorded":
                probe = {**r, "kind": old["was_kind"]}
                if not applies(rule, probe):  # the refined ruling no longer covers it: put it back
                    r["kind"], r["outcome"] = old["was_kind"], old["was_outcome"]
                    del r["relabel"]
                    lines[i] = json.dumps(r, sort_keys=True, separators=sep, ensure_ascii=ascii_) + "\n"
                    n += 1
                    print(f"{p}: restored run {r['run']} {r['account']} {r['mode']} {r['transport']} {r['case']}"
                          f" -> {r['outcome']}")
                continue
            if applies(rule, r):
                r["relabel"] = {"ruling": ruling, "date": rule["date"], "was_kind": r["kind"],
                                "was_outcome": r.get("outcome")}
                r["kind"], r["outcome"] = "recorded", rule["label"]
                lines[i] = json.dumps(r, sort_keys=True, separators=sep, ensure_ascii=ascii_) + "\n"
                n += 1
                print(f"{p}: relabelled run {r['run']} {r['account']} {r['mode']} {r['transport']} {r['case']}")
        if n:
            with open(p, "w") as f:
                f.writelines(lines)
        total += n
    print(f"ruling {ruling}: {total} rows changed")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
