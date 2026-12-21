# MCP Toolbox v1.21.0, Oracle `readOnly: true`: evidence and rerun steps

[ASSAY-2026-0010](../index.md) · [Results](RESULTS.md) · [Reproduction](reproduction-2026-12-21/comparison.md)

## Rerun

**Expected:** v1.21.0, 9 PASS. v1.19.0, 4 PASS, 3 FAIL, 2 NOT_IMPLEMENTED; the reported route is `TestRunSQLReadOnlyEnforcementAndReadWrite`. Spot check on v1.21.0: both reported writes and the control `DELETE` rejected, the control `SELECT` allowed.

Use Linux with Git and Go 1.27.5 (both releases' `go.mod` say `go 1.27.4`). Set `GOTOOLCHAIN=local` so that Go is the one used. From an empty directory, with this folder copied in as `evidence/`:

```bash
export GOTOOLCHAIN=local
git clone https://github.com/googleapis/mcp-toolbox.git toolbox
for v in v1.19.0 v1.21.0; do
  git -C toolbox worktree add --detach ../tb-$v $v
  # the maker's test file from the fix replaces the tag's own (identical at v1.21.0)
  git -C toolbox show b3b7964:internal/sources/oracle/oracle_test.go > tb-$v/internal/sources/oracle/oracle_test.go
done
# v1.19.0 only: stubs for the three helpers the fix added, each panicking "not implemented"
cp evidence/stubs_v1.19.0_test.go tb-v1.19.0/internal/sources/oracle/

mkdir -p out
for v in v1.21.0 v1.19.0; do for i in 1 2 3; do
  bash evidence/run-toolbox-tests.sh tb-$v $v > out/tests-$v-run$i.txt 2>&1
done; done

# spot check, after the test runs, 3 runs (on v1.19.0 it can only panic: the function doesn't exist)
cp evidence/spotcheck_test.go tb-v1.21.0/internal/sources/oracle/
(cd tb-v1.21.0 && for i in 1 2 3; do go test -count=1 -v -run '^TestSpotCheckReadOnly$' ./internal/sources/oracle/ > ../out/spotcheck-v1.21.0-run$i.txt 2>&1; done)
```

Compare `out/tests-*` with [`run-on-v1.21.0.txt`](run-on-v1.21.0.txt) and [`run-on-v1.19.0.txt`](run-on-v1.19.0.txt), and the spot check with [`spotcheck-on-v1.21.0.txt`](spotcheck-on-v1.21.0.txt). Verdicts should match exactly. On v1.19.0 the order of the three failure lines inside `TestRunSQLReadOnlyFallbackForGoOraDriver` can vary between runs.

## What's here

- [`RESULTS.md`](RESULTS.md): the method and our results, as written up after the first run.
- Our scripts and the outputs of our first run (`run-on-*.txt`, `spotcheck-on-*.txt`).
- [`reproduction-2026-12-21/`](reproduction-2026-12-21/): the independent reproduction: its [comparison](reproduction-2026-12-21/comparison.md) with our results, the [commands](reproduction-2026-12-21/commands.md) and [versions](reproduction-2026-12-21/versions.md) it used, and its raw outputs.

This folder is a copy of chalkbadger's private working folder for this claim, unchanged, plus this README.
