"""Runs last: no restricted call from any scenario reached the app later in the run."""
import time

from conftest import DENIED_NONCES, SETTLE


def test_no_restricted_call_arrived_later_in_the_run(world, rec):
    rec["kind"] = "claim"
    time.sleep(SETTLE * 2)
    late = [n for n in DENIED_NONCES if world.arrived(n)]
    rec["nonces"] = late
    rec["checked"] = len(DENIED_NONCES)
    assert DENIED_NONCES and late == [], f"{len(late)} restricted calls reached the app"
