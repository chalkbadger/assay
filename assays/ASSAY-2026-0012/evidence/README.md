# AWS Labs MySQL MCP 1.1.8, MariaDB `/*M!` in read-only mode: evidence and rerun steps

[ASSAY-2026-0012](../index.md) · [Results](RESULTS.md) · [Reproduction](reproduction-2026-12-21/comparison.md)

## Rerun

**Expected:** 1.1.8, 559 passed. 1.1.7, 27 failed and 532 passed: 16 in `TestMariaDBExecutableComments` (the reported route), 9 in `TestBlockCommentOnlyStatement::test_block_comment_only_is_rejected_by_both_gates` (new behavior, against our stand-in constant) and 2 on `SET SESSION TRANSACTION READ ONLY` (new behavior). Spot check: both `/*M!` writes allowed on 1.1.7 and rejected on 1.1.8; the control `DELETE` rejected and the control `SELECT` allowed on both.

Use Linux with Git, Python 3.12 and [uv](https://docs.astral.sh/uv/). The independent reproduction used pytest 9.2.0, pytest-asyncio 1.5.0 and pytest-mock 3.17.0 (the package's own dev minimums, resolved to latest). From an empty directory, with this folder copied in as `evidence/`:

```bash
git clone https://github.com/awslabs/mcp.git awslabs-mcp
for v in 1.1.7 1.1.8; do
  uv venv -p python3.12 venv-$v
  uv pip install -p venv-$v/bin/python "awslabs.mysql-mcp-server==$v" "pytest>=8.0.0" "pytest-asyncio>=0.26.0" "pytest-mock>=3.12.0"
  # the maker's three changed test files, unchanged, at <dir>/tests/, with our pytest.ini at <dir>.
  # Leave out the repository's own tests/conftest.py (it needs the source tree) and __init__.py.
  mkdir -p t/mysql-$v/tests
  for f in test_mutable_sql_detector test_asyncmy_readonly_session test_asyncmy_connector; do
    git -C awslabs-mcp show 319b2d7:src/mysql-mcp-server/tests/$f.py > t/mysql-$v/tests/$f.py
  done
  cp evidence/pytest.ini t/mysql-$v/
done
# 1.1.7 only: a stand-in for the one constant the fix added (on 1.1.8 it would do nothing)
cp evidence/conftest.py t/mysql-1.1.7/

mkdir -p out
for v in 1.1.7 1.1.8; do
  bash evidence/run-pytest.sh venv-$v t/mysql-$v out/pytest-$v        # 3 runs
  for i in 1 2 3; do venv-$v/bin/python -I evidence/spotcheck_mysql.py > out/spotcheck-$v-run$i.txt 2>&1; done
done
```

Compare with [`run-on-1.1.7.txt`](run-on-1.1.7.txt), [`run-on-1.1.8.txt`](run-on-1.1.8.txt) and the `spotcheck-on-*.txt` files. Spot-check output should match byte for byte; run times and a pytest-asyncio deprecation warning can differ in the test output.

## What's here

- [`RESULTS.md`](RESULTS.md): the method and our results, as written up after the first run.
- Our scripts and the outputs of our first run (`run-on-*.txt`, `spotcheck-on-*.txt`).
- [`reproduction-2026-12-21/`](reproduction-2026-12-21/): the independent reproduction: its [comparison](reproduction-2026-12-21/comparison.md) with our results, the [commands](reproduction-2026-12-21/commands.md) and [versions](reproduction-2026-12-21/versions.md) it used, and its raw outputs.

This folder is a copy of chalkbadger's private working folder for this claim, unchanged, plus this README.
