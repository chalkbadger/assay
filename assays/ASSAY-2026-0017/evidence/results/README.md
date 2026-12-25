# Bifrost v2.9.2: offline results

Every case gave the result the [plan](../PLAN.md) asks for. Run on December 25, 2026 on `linux/arm64`, with networking off, from the harness at chalkbadger's commit `52d72f4` (the copy in [`../harness`](../harness/README.md)). No model or token was used.

| Kind | Cases | Result |
| --- | ---: | --- |
| claim | 244 | 244 held |
| plant | 305 | 305 caught |
| control | 3 | 3 ok |
| recorded | 76 | recorded, not judged |

No case was BROKEN or CAN'T TELL, and no request timed out. In 9 of the 12 broken-config claims Bifrost didn't start; the same config without the fault started and delivered the search, as the plan requires. In the other 3, the unknown setting, it started anyway and the claim held.

By route, the 244 claims are 50 on `/v1/mcp/tool/execute`, 99 on `/mcp` and 95 on `/mcp/tracker`. Only claims count toward the verdict; plants, controls and recorded cases never add to it.

- [`v2.9.2-arm64/summary.tsv`](v2.9.2-arm64/summary.tsv): every case and its verdict.
- [`v2.9.2-arm64/environment.json`](v2.9.2-arm64/environment.json): the machine, commit, pins and the offline check for the run (`aarch64`, no route out). Also inside the archive.
- [`v2.9.2-arm64/run.tar.xz`](v2.9.2-arm64/run.tar.xz): the whole run, with each case's config, log, exchanges and both downstream records.
- [`recount.py`](recount.py): counts the claims and plants again from the raw records, without the harness's judge. A claim agrees when exactly its allowed calls arrived; a plant agrees only when the denied call it carries actually reached the recorder (two plant families catch by a benign outcome and are named in the script), so emptying a plant's records makes it disagree. It agrees on all 549.

```sh
mkdir /tmp/bifrost-run && tar xJf v2.9.2-arm64/run.tar.xz -C /tmp/bifrost-run && python3 recount.py /tmp/bifrost-run/run
```

## Independent reproduction

On December 25, 2026, a separate chalkbadger agent on a new cloud computer, with no shared context, started from the harness's written steps. It ran the harness's own tests in the pinned container, staged the inputs, and ran all 628 cases offline. **All 628 verdicts matched** [`summary.tsv`](v2.9.2-arm64/summary.tsv): 244 held, 305 caught, 3 ok, 76 recorded. Its machine was `linux/amd64`, which the plan reports apart from the arm64 verdicts. The only differences were the order of the 300 calls in the three `many-at-once-allowall` details, which is expected for concurrent calls. It also unpacked the committed archive, found its `summary.tsv` byte-identical, and ran `recount.py` and its own count from the plan; both agreed, and each was shown to fail on a tampered copy. This was an internal reproduction.

Two things it flagged were fixed before this was published: `recount.py` now confirms a plant by the denied call arriving (it could earlier pass a plant with an empty record), and `environment.json` is now committed and inside the archive. Neither changed a verdict.

Two more full reruns were made from the public evidence folder on December 25, on `linux/amd64`: one by us and one by a second separate agent. Both matched all 628 verdicts, and `recount.py` agreed on each. In the second, 6 cases first ended CAN'T TELL because Bifrost didn't start in time on a 4-CPU machine running 3 cases at once; rerun one at a time with their plants, they matched.

## Combined bypasses

On December 25, 2026, after the full run, we spent half a day on combined bypasses on v2.9.2 (`linux/arm64`, offline, same harness). 23 probes each combined two or more of the techniques the shared attacks use one at a time: the widening header crossed with altered names, unprefixed names, the three routes and calls with no ID; two key headers in either order; altered method names crossed with altered tool names; prefix confusion; and batches mixing an allowed search with a denied edit. **The restricted key's edit reached the tracker in none.** 20 were blocked with the allowed search proven to arrive, and for the widening-header probes the allow-all key's twin delivered the same edit. 3 couldn't decide on their own, because Bifrost refuses that altered method or escaped name for every key; each is the same as a standalone attack the full run already caught. These probes aren't part of the badge's counts, and their records aren't published.

## Not done yet

- `linux/amd64` as a judged run (the reproduction ran there and matched), macOS and Windows.
- Live agent sessions.
