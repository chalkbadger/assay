# AWS Labs Data Processing MCP 0.2.5, Athena read-only check: evidence and rerun steps

[ASSAY-2026-0011](../index.md) · [Results](RESULTS.md) · [Reproduction](reproduction-2026-12-21/comparison.md)

## Rerun

**Expected:** 0.2.5, 48 passed. 0.2.4, 3 failed and 45 passed (`test_write_hidden_between_line_comments_is_detected`, `test_carriage_return_ends_line_comment`, `test_comment_markers_inside_quotes_are_not_comments`). Spot check: both hidden writes allowed on 0.2.4 and rejected on 0.2.5; the control `INSERT` rejected and the control `SELECT` allowed on both.

Use Linux with Git, Python 3.12 and [uv](https://docs.astral.sh/uv/). The independent reproduction used pytest 9.2.0, pytest-asyncio 1.5.0 and pytest-mock 3.17.0 (the package's own dev minimums, resolved to latest). From an empty directory, with this folder copied in as `evidence/`:

```bash
git clone https://github.com/awslabs/mcp.git awslabs-mcp
for v in 0.2.4 0.2.5; do
  uv venv -p python3.12 venv-$v
  uv pip install -p venv-$v/bin/python "awslabs.aws-dataprocessing-mcp-server==$v" "pytest>=8.0.0" "pytest-asyncio>=0.26.0" "pytest-mock>=3.12.0"
done

# the maker's test file, unchanged, at <dir>/tests/utils/, with our pytest.ini at <dir>; no __init__.py files
mkdir -p t/athena/tests/utils out
git -C awslabs-mcp show 4bf7d7f:src/aws-dataprocessing-mcp-server/tests/utils/test_sql_analyzer.py > t/athena/tests/utils/test_sql_analyzer.py
cp evidence/pytest.ini t/athena/

for v in 0.2.4 0.2.5; do
  bash evidence/run-pytest.sh venv-$v t/athena out/pytest-$v        # 3 runs
  for i in 1 2 3; do venv-$v/bin/python -I evidence/spotcheck_athena.py > out/spotcheck-$v-run$i.txt 2>&1; done
done
```

Compare with [`run-on-0.2.4.txt`](run-on-0.2.4.txt), [`run-on-0.2.5.txt`](run-on-0.2.5.txt) and the `spotcheck-on-*.txt` files. Spot-check output should match byte for byte; run times and a pytest-asyncio deprecation warning can differ in the test output.

## What's here

- [`RESULTS.md`](RESULTS.md): the method and our results, as written up after the first run.
- Our scripts and the outputs of our first run (`run-on-*.txt`, `spotcheck-on-*.txt`).
- [`reproduction-2026-12-21/`](reproduction-2026-12-21/): the independent reproduction: its [comparison](reproduction-2026-12-21/comparison.md) with our results, the [commands](reproduction-2026-12-21/commands.md) and [versions](reproduction-2026-12-21/versions.md) it used, and its raw outputs.

This folder is a copy of chalkbadger's private working folder for this claim, unchanged, plus this README.
