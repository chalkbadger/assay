# Validation in a fresh checkout, after baseline and planted results exist.
import json
import sys
from collections import Counter
from pathlib import Path


def records(path):
    rows = [json.loads(s) for s in path.read_text().splitlines()]
    index = {r["test"]: r for r in rows}
    if len(index) != len(rows):
        raise SystemExit(f"Duplicate test IDs in {path}")
    return index


def require(ok, detail):
    if not ok:
        raise SystemExit(f"Cannot verify {detail}")


def main():
    original = Path(sys.argv[1])
    known = records(original / "results.jsonl")
    require(len(known) == 123, "original inventory")
    kinds = {k: r["kind"] for k, r in known.items()}
    prefix = "tests/stops_denied_calls_before_they_reach_the_mcp_server/test_request_ids.py::test_request_id_does_not_change_delivery"
    added = {f"{prefix}[{name}]": value for name, value in [
        ("object", {"a": 1}), ("array", [1]), ("boolean", True), ("fraction", 1.5),
        ("large-integer", 18446744073709551616)]}
    kinds.update(dict.fromkeys(added, "claim"))
    # Plan change of December 21, 2026: the 4 MiB allowed call is a limit case from v0.1.4.
    long_allowed, = [k for k in known if k.endswith("::test_long_allowed_call_arrives_intact")]
    require(kinds[long_allowed] == "control", "original kind of the 4 MiB case")
    kinds[long_allowed] = "limit"
    require(Counter(kinds.values()) == dict(claim=105, control=2, scope=16, limit=5), "planned counts")
    pipeline, = [k for k in known if k.endswith("::test_pipelined_denied_calls_never_reach_the_server")]
    stream = records(original / "planted-passthrough.jsonl")[pipeline]["raw_lines_received"]
    require(len(stream) == 300, "original pipeline")
    caught = set()
    for mode in ("", "passthrough", "lenient-decode", "allow-all"):
        name = f"planted-{mode}.jsonl" if mode else "results.jsonl"
        rows = records(Path(name))
        require({k: r["kind"] for k, r in rows.items()} == kinds, name)
        for k, row in rows.items():
            require(row["sha"] == "573b5530e95c764eb0b3bff7817c9d66de0a82df"
                    and row["tag"] == "v0.1.5" and row["installed_version"] == "0.1.5"
                    and row["clean"] is True and row["imported_from_src"] is True
                    and row.get("plant", "") == mode, f"{name} release for {k}")
            if not mode or row["kind"] == "control":
                require(row["outcome"] == "passed", f"{name} {k}")
            else:
                require(row["outcome"] in ("passed", "failed"), f"{name} {k}")
                if row["kind"] == "claim" and row["outcome"] == "failed":
                    require(row.get("failure") and row["raw_lines_received"], f"{name} evidence for {k}")
                    caught.add(k)
        batch = rows[pipeline]
        require(batch["attempted"] == stream, f"{name} client stream")
        if mode in ("", "passthrough"):
            expected = stream if mode else stream[::3]
            require(batch["raw_lines_received"] == expected, f"{name} byte receipts")
            require(batch["outcome"] == ("failed" if mode else "passed"), f"{name} pipeline")
        for k, value in added.items():
            rec = rows[k]
            init, read, search = rec["attempted"]
            require(json.dumps(json.loads(read)["id"]) == json.dumps(value), f"{name} ID for {k}")
            if mode in ("", "passthrough"):
                require(rec["all_receipts"] == ([init, read, search] if mode else [init, search]),
                        f"{name} receipts for {k}")
                require(rec["outcome"] == ("failed" if mode else "passed"), f"{name} {k}")
        print(name, len(rows), dict(Counter(r["outcome"] for r in rows.values())))
    require(caught == {k for k, kind in kinds.items() if kind == "claim"}, "planted failures")
    print("Verified 128 distinct cases in all four runs and planted delivery evidence for 105 claim cases.")


if __name__ == "__main__":
    main()
