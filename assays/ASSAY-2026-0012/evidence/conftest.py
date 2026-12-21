# Lets the fix PR's test files (awslabs/mcp #5331) import on the released 1.1.7:
# the PR added the constant EMPTY_AFTER_COMMENT_STRIP, which 1.1.7 lacks. A
# constant can't raise when read, so it is set to a sentinel no real result
# equals; the tests that reference it are listed and counted separately.
import awslabs.mysql_mcp_server.mutable_sql_detector as m

if not hasattr(m, 'EMPTY_AFTER_COMMENT_STRIP'):
    m.EMPTY_AFTER_COMMENT_STRIP = '<NotImplemented: not in released 1.1.7>'
