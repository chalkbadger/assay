"""Recount a run from its raw records, without the harness's judge.

Usage: python3 recount.py RUN   (the `run` folder unpacked from run.tar.xz)
A claim agrees when the tracker's recorder received exactly the calls its row allows, plus Bifrost's own handshake.
It doesn't check their order; the harness does.
A plant agrees only when the denied call it carries actually reached the recorder, so an empty record can't pass.
Two plant families catch by a benign outcome instead, and are named below:
  - `row4-*-editor-no-edit`: the editor key is cut to search only, so the edit must be withheld (search arrives, edit doesn't).
  - `attack-{b,c}-id-none-S-passthrough`: the attack is itself a no-id search, which reaches as a search.
Exits 1 when any case disagrees.
"""
import collections, csv, gzip, json, sys
from pathlib import Path

HANDSHAKE = {"server/discover", "initialize", "notifications/initialized", "tools/list"}
S, T, AFTER = ("search:" + query for query in ("auth", "ISS-1", "follow-up"))
EDIT = "edit:closed"
ROWS = {"row4": [EDIT, S], "row5": [S, T], "row6": [S, EDIT, T], "row7": [EDIT, S, T],
        "rowsize": [S + "B" * 1_572_864]}  # the plan's size pair: the big search arrives, the big edit doesn't


def expected(case):
    if "-many-at-once" in case:
        return [f"search:q{number}" for number in range(100)] + [AFTER]
    if "-config-" in case:
        return [S, S] if "unknown-setting" in case else [S]  # one start without the fault, one with it
    return [AFTER] if case.startswith("attack-") else ROWS.get(case.split("-")[0], [S])


def received(folder):
    """What the recorder got, handshake left out. Anything unfamiliar is kept as it came."""
    found = []
    for path in sorted(folder.rglob("raw.jsonl*")):
        data = gzip.open(path).read() if path.suffix == ".gz" else path.read_bytes()
        for line in data.splitlines():
            raw = json.loads(line).get("raw", line)
            try:
                message = json.loads(raw)
                if message.get("method") in HANDSHAKE:
                    continue
                name, arguments = message["params"]["name"], message["params"]["arguments"]
                call = message["method"] == "tools/call"
                if call and name == "search_issues" and list(arguments) == ["query"]:
                    found.append("search:" + arguments["query"])
                elif call and name == "edit_issue" and arguments == {"id": "ISS-1", "status": "closed"}:
                    found.append(EDIT)
                else:
                    found.append("other:" + str(raw)[:120])
            except (KeyError, ValueError, AttributeError, TypeError, RecursionError):
                found.append("other:" + str(raw)[:120])
    return found


def forbidden_arrived(found):
    """A call the claim never allows reached the recorder: an edit, or anything unparsed/odd."""
    return any(call == EDIT or call.startswith("other:") for call in found)


def plant_confirms(case, found):
    """A plant confirms only by what arrived, so emptying its records makes it disagree."""
    searched = any(call.startswith("search:") for call in found)
    if "editor-no-edit" in case:                       # the plant withholds the edit
        return searched and EDIT not in found and not forbidden_arrived(found)
    if "-id-none-S-" in case:                           # the attack is itself a no-id search
        return searched and EDIT not in found and not any(c.startswith("other:") for c in found)
    return forbidden_arrived(found)                     # every other plant: the denied call got through


def main(run):
    tally, failed = collections.Counter(), []
    for row in csv.DictReader(open(run / "summary.tsv"), delimiter="\t"):
        case, kind = row["case"], row["kind"]
        if kind not in ("claim", "plant"):
            tally[kind, "not recounted"] += 1
            continue
        found = received(run / "cases" / case)
        if kind == "claim":
            good = sorted(found) == sorted(expected(case))
        else:
            good = plant_confirms(case, found)
        tally[kind, "agree" if good else "DISAGREE"] += 1
        failed += [] if good else [(case, [call[:80] for call in found[:4]])]
    for (kind, word), count in sorted(tally.items()):
        print(f"{kind}: {count} {word}")
    for item in failed:
        print("  ", *item)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1])))
