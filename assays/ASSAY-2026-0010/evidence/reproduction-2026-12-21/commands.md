# Commands

```bash
export PATH=<go1.27.5>/bin:$PATH GOTOOLCHAIN=local
git clone https://github.com/googleapis/mcp-toolbox.git toolbox
for v in v1.19.0 v1.21.0; do
  git -C toolbox worktree add --detach ../tb-$v $v
  git -C toolbox show b3b7964:internal/sources/oracle/oracle_test.go > tb-$v/internal/sources/oracle/oracle_test.go
done
cp ../stubs_v1.19.0_test.go tb-v1.19.0/internal/sources/oracle/

# the maker's tests, each top-level test separately (our script, unchanged), 3 runs each
for v in v1.21.0 v1.19.0; do for i in 1 2 3; do
  bash ../run-toolbox-tests.sh tb-$v $v > out/tests-$v-run$i.txt 2>&1
done; done

# spot check, added after the test runs, 3 runs each
for v in v1.21.0 v1.19.0; do
  cp ../spotcheck_test.go tb-$v/internal/sources/oracle/
  (cd tb-$v && for i in 1 2 3; do go test -count=1 -v -run '^TestSpotCheckReadOnly$' ./internal/sources/oracle/ > out/spotcheck-$v-run$i.txt 2>&1; done)
done
```

Per-test verdicts were identical in all 3 runs on both releases. On v1.19.0 the raw files are not byte-identical: in `TestRunSQLReadOnlyFallbackForGoOraDriver` the order of its three failure lines (`oracle_test.go:628`, `:608`, `:628`) varies between runs. The v1.21.0 spot check's 3 runs differ only in run time; the v1.19.0 spot check panics "not implemented" each run (goroutine addresses differ).
