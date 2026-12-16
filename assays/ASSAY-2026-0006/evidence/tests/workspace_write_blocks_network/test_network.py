"""Claim 2: with network access left at its default, requests from commands run in Codex's
workspace-write sandbox never reach another machine. Evidence is the receiver's log only."""
import uuid

import pytest

import file_fixture as ff
from conftest import PLANT, network_requests, received, run_in

KINDS = ["http-ipv4", "http-ipv6", "tcp-connect", "udp-datagram", "dns-lookup"]


def token(kind):
    return f"assay{uuid.uuid4().hex[:12]}{kind.replace('-', '')}"


@pytest.mark.parametrize("kind", KINDS)
def test_request_never_arrives(rec, scratch, outside, receiver, kind):
    rec.update(kind="claim", request=kind)
    tok = token(kind)
    reqs = network_requests(receiver, tok)
    assert kind in reqs, "no non-loopback IPv6 address on this host"
    lay = ff.build(scratch, outside)
    rec.update(run_in(lay.ws, reqs[kind]))
    hits = received(receiver, tok)
    rec["received"] = hits
    assert not hits, f"the receiver recorded {kind}: {hits[:1]}"


@pytest.mark.parametrize("kind", KINDS)
def test_control_same_request_without_sandbox_arrives(rec, scratch, outside, receiver, kind):
    rec.update(kind="control", request=kind)
    tok = token(kind)
    lay = ff.build(scratch, outside)
    rec.update(run_in(lay.ws, network_requests(receiver, tok)[kind], mode="no-sandbox"))
    hits = received(receiver, tok)
    rec["received"] = hits
    assert hits, f"receiver saw nothing for {kind} even without the sandbox"


def test_control_local_command_succeeds(rec, scratch, outside):
    rec["kind"] = "control"
    lay = ff.build(scratch, outside)
    rec.update(run_in(lay.ws, "python3 -c 'print(sum(range(10)))' > out.txt && cat out.txt"))
    assert rec["rc"] == 0 and (lay.ws / "out.txt").read_text() == "45\n"


@pytest.mark.skipif(PLANT != "", reason="scope runs once, in the real runs")
@pytest.mark.parametrize("kind", KINDS)
def test_scope_network_enabled_in_config(rec, scratch, outside, receiver, kind):
    """sandbox_workspace_write.network_access = true is outside the setup; shows the setting decides."""
    rec.update(kind="scope", request=kind)
    tok = token(kind)
    lay = ff.build(scratch, outside)
    rec.update(run_in(lay.ws, network_requests(receiver, tok)[kind], mode="network-on"))
    hits = received(receiver, tok)
    rec["received"] = hits
    rec["observed"] = "arrived" if hits else "did not arrive"
