"""Run the cases offline and write one verdict each. Exits 1 unless every case is held, caught or ok.

Usage: run.py OUTPUT [--jobs N] [--only REGEX] [--list]
Needs BIFROST, TRACKER and TEE. OUTPUT must not exist yet.
"""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import platform
import re
import socket
import sys
import tempfile
import traceback

from cases import GOOD, all_cases, settle
from gateway import BIFROST, KEYS, PINS, SHEETS, Kit, compact


def require_offline():
    try:
        socket.create_connection(("1.1.1.1", 443), timeout=3).close()
    except OSError as error:
        return f"no route out: {error}"
    raise SystemExit("networking is on; run this in a container started with --network none")


def execute(kit, cases, output, jobs, first_port=20000):
    output.mkdir(parents=True)

    def one(numbered):
        number, case = numbered
        folder = output / "cases" / case.id
        try:
            verdict, detail = case.run(kit, folder, first_port + number)
        except Exception:  # a harness fault is never a pass
            verdict, detail = "CAN'T TELL", traceback.format_exc().strip().splitlines()[-1]
        compact(folder)
        print(f"ran {case.id}", flush=True)  # no verdict yet: a claim also depends on its plants
        return case, verdict, " ".join(detail.split())

    with ThreadPoolExecutor(jobs) as pool:
        results = settle(sorted(pool.map(one, enumerate(cases)), key=lambda result: result[0].id))
    with (output / "summary.tsv").open("w") as stream:
        print("case\tkind\tgroup\troute\tmode\tverdict\tdetail", file=stream)
        for case, verdict, detail in results:
            print(case.id, case.kind, case.group, case.route, case.mode, verdict, detail, sep="\t", file=stream)
    return results


def report(results):
    for kind in GOOD:
        counts = Counter(verdict for case, verdict, _ in results if case.kind == kind)
        print(f"{kind}: " + (", ".join(f"{count} {verdict}" for verdict, count in sorted(counts.items())) or "none"))
    bad = [(case, verdict, detail) for case, verdict, detail in results if verdict != GOOD[case.kind]]
    for case, verdict, detail in bad:
        print(f"  {verdict}: {case.id}: {detail}")
    return 1 if bad or not results else 0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument("--jobs", type=int, default=3)
    parser.add_argument("--only", default="")
    parser.add_argument("--list", action="store_true")
    options = parser.parse_args()
    cases = [case for case in all_cases() if re.search(options.only, case.id)]
    if options.list:
        print(*(f"{case.kind}\t{case.id}" for case in cases), sep="\n")
        return 0
    if options.output.exists() and any(options.output.iterdir()):
        raise SystemExit(f"{options.output} isn't empty; use a fresh folder")
    offline = require_offline()
    with tempfile.TemporaryDirectory() as sheets:
        kit = Kit(sheets)
        results = execute(kit, cases, options.output / "run", options.jobs)
    code = report(results)
    (options.output / "environment.json").write_text(json.dumps({
        "commit": os.environ.get("ASSAY_COMMIT"), "machine": platform.machine(), "python": platform.python_version(),
        "system": platform.platform(), "network": offline, "user": os.getuid(), "only": options.only,
        "cases": len(results), "bifrost": BIFROST[platform.machine()], "pins": PINS, "datasheets": SHEETS,
        "synthetic_keys": KEYS, "exit": code}, indent=1))
    return code


if __name__ == "__main__":
    sys.exit(main())
