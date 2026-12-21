# Commands

```bash
# packages, from PyPI, hash-checked against PyPI's JSON digests
pip download --no-deps --only-binary=:all: -d dl/<pkg>__<v> "awslabs.mysql-mcp-server==<v>"   # v = 1.1.7, 1.1.8
uv venv -p /usr/bin/python3 venvs/mysql-<v>
uv pip install -p venvs/mysql-<v>/bin/python dl/<pkg>__<v>/*.whl "pytest>=8.0.0" "pytest-asyncio>=0.26.0" "pytest-mock>=3.12.0"

# test dirs: the maker's three changed test files, unchanged, plus our pytest.ini;
# our conftest.py only in the 1.1.7 dir. The repo's own tests/conftest.py (an RDS CA
# bundle check that looks relative to the source tree) was not copied.
for v in 1.1.7 1.1.8; do
  mkdir -p t/mysql-$v/tests
  for f in test_mutable_sql_detector test_asyncmy_readonly_session test_asyncmy_connector; do
    git -C awslabs-mcp show 319b2d7:src/mysql-mcp-server/tests/$f.py > t/mysql-$v/tests/$f.py
  done
  cp ../pytest.ini t/mysql-$v/
done
cp ../conftest.py t/mysql-1.1.7/

# the maker's tests, 3 runs each (our script, unchanged)
bash ../run-pytest.sh venvs/mysql-1.1.7 t/mysql-1.1.7 out/pytest-1.1.7
bash ../run-pytest.sh venvs/mysql-1.1.8 t/mysql-1.1.8 out/pytest-1.1.8

# spot check, 3 runs each
for i in 1 2 3; do venvs/mysql-<v>/bin/python -I ../spotcheck_mysql.py > out/spotcheck-<v>-run$i.txt 2>&1; done

# per-test table for comparison.md
python3 -I compare_table.py venvs/mysql-1.1.7 venvs/mysql-1.1.8 t/mysql-1.1.7 t/mysql-1.1.8 out/pytest-1.1.7 out/pytest-1.1.8 ../run-on-1.1.7.txt ../run-on-1.1.8.txt 1.1.7 1.1.8
```

Run summaries printed by `run-pytest.sh`:

```
== 1.1.7                                == 1.1.8
run 1: 27 failed, 532 passed in 2.87s   run 1: 559 passed in 2.30s
run 2: 27 failed, 532 passed in 3.00s   run 2: 559 passed in 2.30s
run 3: 27 failed, 532 passed in 2.98s   run 3: 559 passed in 2.29s
```

The same 27 tests failed in each 1.1.7 run; the 3 spot-check outputs per release are byte-identical.
