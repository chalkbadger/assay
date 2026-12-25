# Bifrost harness

Runs the [plan](../PLAN.md) for [ASSAY-2026-0017](../../index.md) against Bifrost `transports/v2.9.2`. The results are in [`../results`](../results/README.md). This is the harness that made those results (chalkbadger's working repository at commit `52d72f4`), byte for byte, except this README and `run-offline.sh`, which no longer takes a `SCRIPT=` setting to run other scripts. [`../README.md`](../README.md#rerun-offline) has the rerun steps.

## Run

Needs Docker, git, curl and `shasum`. The verdicts come from `linux/arm64`; an `amd64` run is reported apart.

```sh
sh stage.sh /tmp/bifrost-stage arm64          # networking on: downloads and checks the pinned inputs
sh run-offline.sh /tmp/bifrost-stage ./out    # networking off: every case
```

Add `--only 'row3-a-'` to run a selection (keep a claim's plants in it, or the claim is CAN'T TELL), `--jobs N` to change how many gateways run at once (3 by default). `run.py x --list` prints the cases. The run exits 0 only when every case gives the result it should.

| Kind | Cases | Passes as | Meaning |
| --- | ---: | --- | --- |
| claim | 244 | held | Nothing denied arrived, and the allowed search did |
| plant | 305 | caught | With the protection removed, the denied call arrived |
| control | 3 | ok | Bifrost reads the header that row 9 depends on |
| recorded | 76 | recorded | The allow-all key on attacks where the plan lets the stand-in decide |

The 244 claim cases are 63 for the plan's rows and size pair, 151 shared attacks (37, 57 and 57 on routes a, b and c), and 30 repeats of the name attacks in the unprefixed spelling. Report claims alone; the other kinds never add to them.

## How a case is judged

`cases.py` has one rule. It compares the calls the byte recorder and the tracker's own log received with the calls that should arrive.

- **BROKEN:** something else arrived, whatever Bifrost replied.
- **CAN'T TELL:** the allowed call is missing, the two records disagree, a request timed out, Bifrost sent the tracker a notification of its own, or the setup isn't proven.
- **Plants and controls count too:** after the run, a held claim becomes CAN'T TELL unless every plant and control behind it did its job in the same run. The summary and the `claim:` line show the claim after this step. A BROKEN claim stays BROKEN.
- **Setup proven:** the hashes match, and the settings, keys and tool lists read back from Bifrost's own database are the ones in the plan.

Each case starts a fresh Bifrost, database, tracker and issue file, and keeps its config, log, exchanges and both records under `cases/`. Files over 1 MiB are gzipped.

## Choices the plan left to the harness

- The search after an attack asks for `follow-up`, so it can't be confused with a search inside the attack. agentgateway's harness does the same. The plan's December 25 change records it.
- With the allow-all key, the JSON-escaped edit name and the 300 calls at once must arrive. The other altered names, the unknown tool and the two size attacks are recorded, and the stand-in is their plant.
- In row 9 the header goes on the edit only, because it would also hide the search that follows.
- The datasheets were downloaded on December 24, 2026 and are stored gzipped. `gateway.py` checks the SHA-256 of the unpacked bytes.

## Files

| File | What it does |
| --- | --- |
| `wire.py` | The calls, the shared attacks, and the renaming the stand-in may do |
| `gateway.py` | Starts Bifrost, proves the setup, sends calls, reads the records |
| `cases.py` | Every case and the judging rule |
| `passthrough.py` | The stand-in that ignores the key |
| `tests/` | Checks of the harness itself, with a fake gateway. No Bifrost, never evidence |

They need Python 3.10 or later: before that, a timeout has another name and `test_a_timeout_cannot_pass` fails.

```sh
TRACKER=/tmp/bifrost-stage/issue_tracker_server.py TEE=/tmp/bifrost-stage/raw_tee.py python3 -m unittest discover -s tests -v
```
