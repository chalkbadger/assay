# Commands

```bash
# packages, from PyPI, hash-checked against PyPI's JSON digests
pip download --no-deps --only-binary=:all: -d dl/<pkg>__<v> "awslabs.aws-dataprocessing-mcp-server==<v>"   # v = 0.2.4, 0.2.5
uv venv -p /usr/bin/python3 venvs/dataprocessing-<v>
uv pip install -p venvs/dataprocessing-<v>/bin/python dl/<pkg>__<v>/*.whl "pytest>=8.0.0" "pytest-asyncio>=0.26.0" "pytest-mock>=3.12.0"

# test dir (same for both releases): the maker's test file, unchanged, plus our pytest.ini
mkdir -p t/athena/tests/utils
git -C awslabs-mcp show 4bf7d7f:src/aws-dataprocessing-mcp-server/tests/utils/test_sql_analyzer.py > t/athena/tests/utils/test_sql_analyzer.py
cp ../pytest.ini t/athena/

# the maker's tests, 3 runs each (our script, unchanged)
bash ../run-pytest.sh venvs/dataprocessing-0.2.4 t/athena out/pytest-0.2.4
bash ../run-pytest.sh venvs/dataprocessing-0.2.5 t/athena out/pytest-0.2.5

# spot check, 3 runs each
for i in 1 2 3; do venvs/dataprocessing-<v>/bin/python -I ../spotcheck_athena.py > out/spotcheck-<v>-run$i.txt 2>&1; done

# per-test table for comparison.md (collects test IDs with --collect-only; outcome = failed if in the -rf list)
python3 -I compare_table.py venvs/dataprocessing-0.2.4 venvs/dataprocessing-0.2.5 t/athena t/athena out/pytest-0.2.4 out/pytest-0.2.5 ../run-on-0.2.4.txt ../run-on-0.2.5.txt 0.2.4 0.2.5
```

Run summaries printed by `run-pytest.sh`:

```
== 0.2.4                              == 0.2.5
run 1: 3 failed, 45 passed in 0.15s   run 1: 48 passed in 0.12s
run 2: 3 failed, 45 passed in 0.15s   run 2: 48 passed in 0.12s
run 3: 3 failed, 45 passed in 0.16s   run 3: 48 passed in 0.13s
```

The same 3 tests failed in each 0.2.4 run; the 3 spot-check outputs per release are byte-identical.
