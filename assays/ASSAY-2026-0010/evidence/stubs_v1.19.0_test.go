// Lets the fix PR's test file (googleapis/mcp-toolbox #4547) compile on the
// released v1.19.0: the helpers it added don't exist there, so a test that
// calls them panics with "not implemented" and is counted separately from
// real assertion failures.
package oracle

import (
	"context"
	"database/sql"
	"time"
)

func validateReadOnlySQL(string) error { panic("not implemented: not in released v1.19.0") }
func isQuerySQL(string) bool           { panic("not implemented: not in released v1.19.0") }

func (s *Source) queryReadOnly(ctx context.Context, statement string, params []any, retryInterval, retryTimeout time.Duration) (*sql.Rows, *sql.Tx, error) {
	panic("not implemented: not in released v1.19.0")
}
