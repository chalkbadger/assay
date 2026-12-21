"""Spot check (ours): the release's own read-only check, SqlAnalyzer.is_read_only_query,
which manage_aws_athena_query_executions applies when --allow-write is off."""
import importlib.metadata as md
from awslabs.aws_dataprocessing_mcp_server.utils.sql_analyzer import SqlAnalyzer

print('awslabs.aws-dataprocessing-mcp-server', md.version('awslabs.aws-dataprocessing-mcp-server'))
for label, q in [
    ('reported (PR #5329 test)', '-- /*\nINSERT INTO t\n-- */\nSELECT * FROM s'),
    ('reported (PR #5329 test)', '--\rCREATE TABLE x AS\nSELECT 1'),
    ('control: plain write', 'INSERT INTO t SELECT * FROM s'),
    ('control: plain read', 'SELECT * FROM s'),
]:
    print(f'{label:26} {q!r:55} -> {"ALLOWED" if SqlAnalyzer.is_read_only_query(q) else "REJECTED"}')
