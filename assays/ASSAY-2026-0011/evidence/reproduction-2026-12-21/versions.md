# Versions and hashes (independent reproduction, 2026-12-21)

Fresh Linux cloud computer (Linux 6.8.0-147-generic, x86_64, 4 CPUs), nothing reused from the maker's run.

| Item | Value |
|---|---|
| Python | 3.12.3 (`/usr/bin/python3`), venvs made with uv |
| `awslabs.aws-dataprocessing-mcp-server==0.2.4` (before the fix) | `awslabs_aws_dataprocessing_mcp_server-0.2.4-py3-none-any.whl`, sha256 `66f138bfb709def8f7792f96eb3efda934efcb51a8bccb1782584a35cae57d88`, PyPI upload 2026-11-17T22:12:53Z; matches PyPI's published digest |
| `awslabs.aws-dataprocessing-mcp-server==0.2.5` (latest) | `awslabs_aws_dataprocessing_mcp_server-0.2.5-py3-none-any.whl`, sha256 `907c05f41f4b8d06cc59d0249879ecc5eb9cc39caad6fc2487bf0adfb8af3b7d`, PyPI upload 2026-12-21T09:35:57Z; matches PyPI's published digest |
| Test tools (same in both venvs) | pytest 9.2.0, pytest-asyncio 1.5.0, pytest-mock 3.17.0 (the package's dev-group minimums at `4bf7d7f`, resolved to latest) |
| Full dependency lists | `outputs/dataprocessing-0.2.4.freeze.txt`, `outputs/dataprocessing-0.2.5.freeze.txt` (wheel path shortened to `./`) |
| Maker's test file | awslabs/mcp `4bf7d7fa23f3207f56a02a4b46ca4a01f323ef00` (PR #5329), `src/aws-dataprocessing-mcp-server/tests/utils/test_sql_analyzer.py`, sha256 `68d4d43d1efcf6f662e94c0ba5f8df4245fd57e1d7ea97a1f7705947151c2c69`, unchanged |
| Our scripts used | `../run-pytest.sh`, `../pytest.ini`, `../spotcheck_athena.py` from PR #84 branch `readonly-replications-2-2026-12-21`, unchanged |
