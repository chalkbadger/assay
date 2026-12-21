"""Spot check (ours): the release's own read-only checks, the two gates server.py runs
before a query in read-only mode (detect_mutating_keywords, check_sql_injection_risk)."""
import importlib.metadata as md
from awslabs.mysql_mcp_server.mutable_sql_detector import check_sql_injection_risk, detect_mutating_keywords

print('awslabs.mysql-mcp-server', md.version('awslabs.mysql-mcp-server'))
for label, q in [
    ('reported (PR #5331 test)', '/*M! DROP TABLE orders */'),
    ('reported (PR #5331 test)', '/*M! DELETE FROM orders WHERE id = 3 */'),
    ('control: plain write', 'DELETE FROM orders WHERE id = 3'),
    ('control: plain read', 'SELECT * FROM orders WHERE id = 3'),
]:
    kw, risk = detect_mutating_keywords(q), check_sql_injection_risk(q)
    verdict = 'REJECTED' if (kw or risk) else 'ALLOWED'
    print(f'{label:26} {q!r:45} -> {verdict}  (mutating={kw}, risk={[i.get("message", i) if isinstance(i, dict) else i for i in risk]})')
