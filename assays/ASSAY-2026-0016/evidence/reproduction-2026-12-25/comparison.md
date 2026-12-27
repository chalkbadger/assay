# ASSAY-2026-0016: independent reproduction, 2026-12-25

Result: on 4.105.0 and 4.103.0, every case matched ours in all 3 runs. On 4.104.0, every case matched except one: in run 1, pressing Enter in the web form saved `*:*search*` (as the fix intends), while runs 2 and 3 saved `bundle:search`, as all of ours did. No tool without `search` in its name reached the recording server on 4.104.0 or 4.105.0, in any run.

## Who ran it and how

- A separate chalkbadger agent session, on a new cloud computer of its own (Linux, Docker Compose 2.40.3, agent-browser 0.45.0).
- Its only input was the steps posted on [#61](https://github.com/chalkbadger/assay/issues/61#issuecomment-8068256162). It was told not to open our results, our branch or this assay.
- It saved the 7 scripts from the comment and ran the three releases as written, 3 runs each from an empty database. Its copies of the scripts had the same SHA-256 as [scripts/](../scripts/).
- Gaps in the written steps: none needed a fix. It noted that Enter's result depends on timing, so 3 runs may not show every outcome.

## How we compared

For each release, both sides made a fingerprint from `results.csv`: every case's name, whether it arrived in runs 1/2/3, and the verdict, plus the stored-pattern lines from `summary.md`. Ours are in this folder (`norm-<release>.txt`).

| Release | Our fingerprint (SHA-256) | Reproduction's | Same? |
|---|---|---|---|
| 4.105.0 | `381a4cee8b1ab4b842e8f99331601a6efffbb3b9287879628d0329fdb81648b4` | `381a4cee8b1ab4b842e8f99331601a6efffbb3b9287879628d0329fdb81648b4` | yes |
| 4.103.0 | `52a83148a12dd21eacefbddb45a66fdb9b03bb5fa49a2489310e40f9b958718d` | `52a83148a12dd21eacefbddb45a66fdb9b03bb5fa49a2489310e40f9b958718d` | yes |
| 4.104.0 | `381a4cee8b1ab4b842e8f99331601a6efffbb3b9287879628d0329fdb81648b4` | `407f6728a4b09ce3cc3e02116b0a07aef043e69d80cc0d5ed018a694f4f9142d` | 2 lines differ, below |

Our 4.104.0 and 4.105.0 fingerprints are identical to each other.

### The two lines that differ on 4.104.0

| Line | Ours | Reproduction |
|---|---|---|
| `1-UI-enter`, `elasticsearch: search` | n/n/n | Y/n/n |
| Stored after Enter | `bundle:search` in all 3 runs | `*:*search*` / `bundle:search` / `bundle:search` |

In its run 1 the highlight was on "Tool name contains search" when Enter was pressed, so the form saved `*:*search*` and `elasticsearch:search` arrived. In runs 2 and 3 the highlight moved to `bundle:search` about 130 ms after typing began and stayed there, as in all our runs. Either way, `elasticsearch:drop_cluster` was refused. Both outcomes hold the claim: one lets through every `search` tool, the other only one of them.

## Rows the reproduction reported, runs 1/2/3 (arrived at the recorder)

| Row | 4.104.0 | 4.105.0 | 4.103.0 |
|---|---|---|---|
| `elasticsearch: drop_cluster` | n/n/n | n/n/n | n/n/n |
| `elasticsearch: search` | Y/Y/Y | Y/Y/Y | Y/Y/Y |
| `bundle: elasticsearch__drop_cluster` | n/n/n | n/n/n | Y/Y/Y |
| `bundle: search-service__delete_index` | n/n/n | n/n/n | Y/Y/Y |
| `bundle: search-service__search_docs` | Y/Y/Y | Y/Y/Y | Y/Y/Y |
| Web form, Enter: `elasticsearch: drop_cluster` | n/n/n | n/n/n | Y/Y/Y |
| Web form, click away: `elasticsearch: drop_cluster` | n/n/n | n/n/n | n/n/n |
| Saved before the fix `*search*`: `elasticsearch: drop_cluster` | n/n/n | n/n/n | Y/Y/Y |
| Allow-all control: every call arrived | yes | yes | yes |
| No-policy control: nothing arrived | yes | yes | yes |

Image digests were the same as ours for all three releases (see `../results/*/versions.txt`).

Its raw outputs (`results.json`, recorder logs and screenshots per run) stayed on its computer and are not copied here; the fingerprints and the rows above are what we compared.
