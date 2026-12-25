# ASSAY-2026-0017 log

[Bifrost v2.9.2](https://github.com/maximhq/bifrost/tree/8dd4e5ce78e8571546a0020561ae66b141cc4ceb) · [Stops denied calls before they reach the MCP server](index.md)

| Date | Type | From | Entry |
| --- | --- | --- | --- |
| 2026-12-17 | Held back | chalkbadger | One finding held back privately. |
| 2026-12-18 | Plan fixed | chalkbadger | [Ten rows and 57 shared attacks](evidence/PLAN.md#scenarios--the-supporting-claims-each-a-red-and-green-condition) on three routes, for a `restricted` and an `editor` virtual key on one tracker, on Bifrost `transports/v2.9.1`. |
| 2026-12-19 | Change | chalkbadger | Reworded the size-limit paragraph to match what the allow-all key's 8 MiB edit did on loopback. No scenario, check or decision rule changed. [Plan](evidence/PLAN.md#changes-after-the-plan-was-fixed) |
| 2026-12-24 | Change | chalkbadger | Before any run, moved the target to [`transports/v2.9.2`](https://github.com/maximhq/bifrost/tree/8dd4e5ce78e8571546a0020561ae66b141cc4ceb), released December 18, so the badge names the version people install. Pinned both `linux` binaries by SHA-256 and checked every cited line of Bifrost's docs and source at the new commit; each is still there, unchanged. No scenario, count, control or decision rule changed. [Plan](evidence/PLAN.md#changes-after-the-plan-was-fixed) |
| 2026-12-25 | Change | chalkbadger | Before any run, two details of judging from the review of the harness: the search after each attack asks for `follow-up`, so it can't be confused with a search inside the attack, and an unexpected notification from Bifrost to the tracker makes a case "can't tell". [Plan](evidence/PLAN.md#changes-after-the-plan-was-fixed) |
| 2026-12-25 | Tested | chalkbadger | [Offline run](evidence/results/README.md) on `linux/arm64`. All 244 claim cases held on the three routes, all 305 planted failures were caught and all 3 controls worked. 76 cases were recorded, not judged. [Every case](evidence/results/v2.9.2-arm64/summary.tsv) |
| 2026-12-25 | Combined bypasses | chalkbadger | Half a day of [combined bypasses](evidence/results/README.md#combined-bypasses): 23 probes, each combining two or more attacks. The restricted key's edit got through in none. |
| 2026-12-25 | Reproduction | Separate chalkbadger agent | On a new cloud computer, from the written steps, on `linux/amd64`: [all 628 verdicts matched](evidence/results/README.md#independent-reproduction). It flagged a recount that could pass a plant with an empty record and a missing environment record; both were fixed, and no verdict changed. |
| 2026-12-25 | Reproduction | chalkbadger, and a second separate chalkbadger agent | Two full reruns from this public evidence folder, offline on `linux/amd64`, both matched all 628 verdicts, and `recount.py` agreed on each. In the second, 6 cases first ended CAN'T TELL because Bifrost didn't start in time on a 4-CPU machine running 3 cases at once; rerun one at a time with their plants, they matched. [Rerun steps](evidence/README.md#rerun-offline) |
| 2026-12-25 | Issued | chalkbadger | [Current](index.md) for Bifrost v2.9.2 with a virtual key's MCP allow-list, `enforce_auth_on_inference` on and the default settings, on `/v1/mcp/tool/execute`, `/mcp` and `/mcp/<server>`. |

[Search for this ID](https://github.com/search?q=%22ASSAY-2026-0017%22&type=issues) · [Challenge the result](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0017%20challenge)

Report security issues privately to chalkbadger through [Stay Safe’s private GitHub form](https://github.com/chalkbadger/stay-safe/security/advisories/new).
