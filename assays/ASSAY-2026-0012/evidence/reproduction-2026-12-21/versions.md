# Versions and hashes (independent reproduction, 2026-12-21)

Fresh Linux cloud computer (Linux 6.8.0-147-generic, x86_64, 4 CPUs), nothing reused from the maker's run.

| Item | Value |
|---|---|
| Python | 3.12.3 (`/usr/bin/python3`), venvs made with uv |
| `awslabs.mysql-mcp-server==1.1.7` (before the fix) | `awslabs_mysql_mcp_server-1.1.7-py3-none-any.whl`, sha256 `e35fa0b66f98c0841832db81f4203d8f0c2779a55ee2cd92dd67756110678712`, PyPI upload 2026-12-16T11:55:27Z; matches PyPI's published digest |
| `awslabs.mysql-mcp-server==1.1.8` (latest) | `awslabs_mysql_mcp_server-1.1.8-py3-none-any.whl`, sha256 `f92e1a4ed4ec39e845d110a07287dcade2c3bca64b5463bad1b7f858f629db62`, PyPI upload 2026-12-21T09:36:00Z; matches PyPI's published digest |
| Test tools (same in both venvs) | pytest 9.2.0, pytest-asyncio 1.5.0, pytest-mock 3.17.0 (the package's dev-group minimums at `319b2d7`, resolved to latest) |
| Full dependency lists | `outputs/mysql-1.1.7.freeze.txt`, `outputs/mysql-1.1.8.freeze.txt` (wheel path shortened to `./`) |
| Maker's test files | awslabs/mcp `319b2d776ef24c780b02f6d5ca4256ffdd58f74d` (PR #5331), `src/mysql-mcp-server/tests/`, unchanged: `test_mutable_sql_detector.py` sha256 `7f5063765c671228eb0f709433bb3815d7627dc00fbfa406d013911a884a5339`; `test_asyncmy_readonly_session.py` `bdaf31debfb3edc83f1b18ace5d2976055cc0faee41b81167b15653d6fa5b6d7`; `test_asyncmy_connector.py` `2d13a4f417c12d76c2f64f4c17420f3a29b9ad747b5b3daf10bebc9489e05935` |
| Our scripts used | `../run-pytest.sh`, `../pytest.ini`, `../conftest.py` (1.1.7 only), `../spotcheck_mysql.py` from PR #84 branch `readonly-replications-2-2026-12-21`, unchanged |
