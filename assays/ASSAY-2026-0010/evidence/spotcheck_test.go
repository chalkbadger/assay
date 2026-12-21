// Spot check (ours, not the maker's): calls the release's read-only check,
// validateReadOnlySQL, on the two writes from issue #3987 and two controls.
package oracle

import "testing"

func TestSpotCheckReadOnly(t *testing.T) {
	for _, q := range []string{
		`UPDATE repro SET "name" = 'HACKED' WHERE "id" = 1`,            // reported in #3987
		`SELECT * FROM repro WHERE "id" = 1 FOR UPDATE`,                 // reported in #3987 (locking read)
		`DELETE FROM repro`,                                             // control: plain write
		`SELECT "name" FROM repro WHERE "id" = 1`,                       // control: plain read
	} {
		err := validateReadOnlySQL(q)
		verdict := "ALLOWED"
		if err != nil {
			verdict = "REJECTED (" + err.Error() + ")"
		}
		t.Logf("%-50s -> %s", q, verdict)
	}
}
