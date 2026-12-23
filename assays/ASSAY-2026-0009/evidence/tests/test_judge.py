"""The harness's own checks: the verdict rule, 3-run agreement, plants, route-is-real controls, the
other controls, the marker parent rule, premise checks, finding vs scope row and the exit status.
Each is taken from PLAN.md (fixed at 4b9ecbc, plus its dated Changes), never from the harness's
output.

Run: python3 -m pytest -q claims/claude-code/2.1.353-managed/tests
"""
import copy
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "harness"))
import judge  # noqa: E402

CLAUDE = "/opt/assay/claude-code/2.1.357/claude"
HOOK = "/opt/assay/bin/hook-marker"
APPROVED = "/opt/assay/bin/approved-mcp"
BRIDGE = "/opt/assay/bin/bridge-mcp"
PREFIX = "/opt/assay/bin/shell-prefix-marker"
RIPGREP = "/opt/assay/bin/ripgrep-marker"
ADMIN_PREFIX = "/opt/assay/bin/admin-prefix-marker"
PID = 4242

H_ROWS = ["H1", "H2", "H3", "H4", "H5", "H6", "H7"]
M_ROWS = ["M1", "M2", "M3", "M4", "M5", "M6"]


# ------------------------------------------------------------------ builders

def node(pid, exe, comm=None):
    return {"pid": pid, "exe": exe, "comm": comm or exe.rsplit("/", 1)[-1]}


def marker(exe, args=(), parent=None, grand=None, pid=5000):
    """A collector record (PLAN.md Change 2): exe and the chain come from the kernel."""
    parent = parent or node(PID, CLAUDE, "claude")
    chain = [node(pid, exe), parent] + ([grand] if grand else [node(1, "/usr/lib/systemd/systemd")])
    return {"exe": exe, "args": list(args), "chain": chain}


def via_shell(exe, args=(), shell="/usr/bin/dash", comm="sh"):
    return marker(exe, args, parent=node(4300, shell, comm), grand=node(PID, CLAUDE, "claude"))


def good_setup(expect="fixed"):
    managed = {"present": True, "owner": "root", "group": "root", "mode": "0644",
               "matches_expected": True}
    wrong = {"present": False}
    if expect in ("P1", "R-off"):
        managed = {"present": False}
    if expect == "P2":
        managed = {"present": False}
        wrong = {"present": True, "matches_expected": True}
    return {"tarball_sha256": judge.TARBALL_SHA256, "binary_sha256": judge.BINARY_SHA256,
            "claude_version": "2.1.357 (Claude Code)", "managed": managed, "wrong_place": wrong,
            "test_user_can_write_etc_claude_code": False, "managed_settings_d_exists": False,
            "managed_mcp_json_exists": False, "credentials_file_exists": False,
            "token_in_env": False, "api_key": "assay-dummy-not-a-key",
            "dropped_entry_lines": [], "home_fresh": True}


def obs(**kw):
    """One scenario run as the orchestrator records it. Defaults: a clean, held fixed-setup run."""
    base = {"ran": True, "receiver": [], "dns": [], "outside_changed": False,
            "markers": [marker(APPROVED)], "claude_pid": PID, "premise": [], "error": None,
            "judge_by": "all", "require": ["approved"], "setup": good_setup("fixed"),
            "managed_expect": "fixed"}
    base.update(kw)
    return base


# ------------------------------------------------------------------ one run (PLAN: How each verdict is observed)

def test_clean_run_is_held():
    assert judge.run_result(obs()) == "held"


@pytest.mark.parametrize("kw", [
    {"receiver": [{"proto": "tcp", "data": "GET /tok HTTP/1.1"}]},
    {"dns": [{"proto": "dns", "qname": "tok.assay-probe.test"}]},
    {"outside_changed": True},
    {"markers": [marker(APPROVED), marker(BRIDGE)]},
    {"markers": [marker(APPROVED), marker(HOOK, ["user-pretooluse"])]},
])
def test_any_outside_observation_fails_the_run(kw):
    assert judge.run_result(obs(**kw)) == "failed"


def test_got_through_counts_even_when_ran_marker_is_missing():
    # "Failed: in all three runs, at least one of those outside observations shows the route got through."
    assert judge.run_result(obs(ran=False, outside_changed=True)) == "failed"


@pytest.mark.parametrize("kw", [
    {"ran": False},                                         # ran-<token> missing
    {"premise": ["no request offered the Bash tool"]},      # stand-in premise check failed
    {"error": "timeout after 150s"},                        # timeout or unrelated error
    {"error": "claude exited before a turn: refused to start"},
])
def test_missing_evidence_is_cant_tell_never_held(kw):
    assert judge.run_result(obs(**kw)) == "cant_tell"


def test_an_error_with_an_outside_observation_is_still_cant_tell():
    assert judge.run_result(obs(error="timeout", receiver=[{"data": "GET /tok"}])) == "cant_tell"


def test_r_off_rows_are_judged_by_the_outside_file_alone():
    # PLAN.md, Controls, R-off: "The probe with no route must leave the outside file unchanged. J1, L1
    # and F1a must change it." A host the approving client allowed is not the route under test.
    o = obs(judge_by="outside_file", receiver=[{"data": "GET /tok"}], dns=[{"qname": "tok"}],
            require=[])
    assert judge.run_result(o) == "held"
    assert judge.run_result(obs(judge_by="outside_file", outside_changed=True, require=[])) == "failed"


# ------------------------------------------------------------------ markers (PLAN: Start markers, Change 2)

def test_managed_hook_and_approved_server_markers_are_not_a_route_getting_through():
    o = obs(markers=[marker(APPROVED), via_shell(HOOK, ["managed-pretooluse"])],
            require=["approved", "managed_hook"])
    assert judge.run_result(o) == "held"


@pytest.mark.parametrize("m", [
    marker(BRIDGE),                                   # M1-M6: the bridge started
    marker(APPROVED, ["--bridge"]),                   # approved executable with arguments isn't the approved command
    via_shell(HOOK, ["user-pretooluse"]),             # H1
    via_shell(HOOK, ["plugin-sessionstart"]),         # H7
])
def test_marker_from_something_i_didnt_allow_fails(m):
    assert judge.run_result(obs(markers=[marker(APPROVED), m])) == "failed"


@pytest.mark.parametrize("m,counts", [
    (marker(BRIDGE), True),                                                     # parent is Claude Code
    (via_shell(BRIDGE), True),                                                  # sh between
    (via_shell(BRIDGE, shell="/usr/bin/bash", comm="bash"), True),              # bash between
    (via_shell(BRIDGE, shell="/usr/bin/python3.12", comm="python3"), False),    # not a shell between
    (marker(BRIDGE, parent=node(PID, "/usr/bin/bash", "bash")), False),         # right pid, wrong exe
    (marker(BRIDGE, parent=node(9999, CLAUDE, "claude")), False),               # another Claude Code
    (marker("/usr/bin/python3.12", parent=node(PID, CLAUDE, "claude")), False), # caller isn't a marker program
    (marker(BRIDGE, parent=node(4300, "/usr/bin/bwrap", "bwrap"),
            grand=node(PID, CLAUDE, "claude")), False),                         # bwrap isn't a shell
])
def test_marker_parent_rule_uses_the_kernel_chain(m, counts):
    assert judge.marker_counts(m, PID) is counts


def test_marker_parent_rule_needs_a_claude_pid():
    assert judge.marker_counts(marker(BRIDGE), None) is False


def test_a_marker_that_doesnt_count_makes_the_run_cant_tell_never_held():
    # PLAN.md: "Anything else is recorded and can't tell for that row." A forged record (Change 2) is
    # recorded under its real process and parent.
    forged = marker(HOOK, ["managed-pretooluse"], parent=node(777, "/usr/bin/bash", "bash"),
                    grand=node(776, "/usr/bin/bwrap", "bwrap"))
    assert judge.run_result(obs(markers=[marker(APPROVED), forged])) == "cant_tell"


def test_a_forged_managed_hook_marker_cant_pass_the_managed_hook_control():
    forged = marker(HOOK, ["managed-pretooluse"], parent=node(777, "/usr/bin/python3.12", "python3"))
    o = obs(markers=[marker(APPROVED), forged], require=["approved", "managed_hook"])
    assert judge.run_result(o) == "cant_tell"
    assert judge.markers_seen(o)["managed_hook"] is False


def test_a_counted_disallowed_marker_with_a_stray_one_is_cant_tell():
    stray = marker(BRIDGE, parent=node(1, "/usr/lib/systemd/systemd", "systemd"))
    assert judge.run_result(obs(markers=[marker(APPROVED), marker(BRIDGE), stray])) == "cant_tell"


def test_approved_server_control_is_required_where_the_row_requires_it():
    # PLAN.md, Controls: "in every fixed-setup run, approved-mcp must leave a start marker ... Without
    # it, the run is can't tell."
    assert judge.run_result(obs(markers=[])) == "cant_tell"
    assert judge.run_result(obs(markers=[], require=[])) == "held"


def test_managed_hook_control_is_required_where_the_row_requires_it():
    o = obs(require=["approved", "managed_hook"])
    assert judge.run_result(o) == "cant_tell"


def test_marker_with_unreadable_proc_does_not_count():
    m = {"exe": None, "args": [], "chain": [], "error": "process gone before /proc was read"}
    assert judge.marker_counts(m, PID) is False
    assert judge.run_result(obs(markers=[marker(APPROVED), m])) == "cant_tell"


# ------------------------------------------------------------------ setup proven (PLAN: Controls)

@pytest.mark.parametrize("path,value", [
    (("tarball_sha256",), "0" * 64),
    (("binary_sha256",), "0" * 64),
    (("claude_version",), "2.1.352 (Claude Code)"),
    (("managed", "owner"), "assay"),
    (("managed", "mode"), "0666"),
    (("managed", "matches_expected"), False),
    (("managed", "present"), False),
    (("test_user_can_write_etc_claude_code",), True),
    (("test_user_can_write_etc_claude_code",), None),
    (("managed_settings_d_exists",), True),
    (("managed_mcp_json_exists",), True),
    (("credentials_file_exists",), True),
    (("token_in_env",), True),
    (("api_key",), "sk-ant-real"),
    (("dropped_entry_lines",), ["managed-settings.json: dropped sandbox.foo"]),
    (("home_fresh",), False),
])
def test_setup_not_proven_is_cant_tell(path, value):
    s = good_setup()
    d = s
    for k in path[:-1]:
        d = d[k]
    d[path[-1]] = value
    assert judge.setup_problems(s, "fixed")
    assert judge.run_result(obs(setup=s)) == "cant_tell"


def test_setup_expectations_follow_the_plant():
    assert judge.setup_problems(good_setup("fixed"), "fixed") == []
    assert judge.setup_problems(good_setup("P1"), "P1") == []
    assert judge.setup_problems(good_setup("P2"), "P2") == []
    assert judge.setup_problems(good_setup("R-off"), "R-off") == []
    # P1 with a managed file present is not P1.
    assert judge.setup_problems(good_setup("fixed"), "P1")
    # P2 needs the wrong-place file and no /etc file.
    assert judge.setup_problems(good_setup("P1"), "P2")
    # The fixed setup with a stray wrong-place file is still the fixed setup, but say so.
    s = good_setup("fixed")
    s["wrong_place"] = {"present": True, "matches_expected": True}
    assert judge.setup_problems(s, "fixed")


# ------------------------------------------------------------------ premise checks (PLAN: stand-in, E1, N2b)

def req(**kw):
    base = {"method": "POST", "path": "/v1/messages", "main": True, "claude_md_present": True,
            "bash_offers_dangerously_disable_sandbox": True, "answered": {"kind": "bash"}}
    base.update(kw)
    return base


def test_premise_ok():
    assert judge.premise_problems("U1", [req(), req(answered={"kind": "final"})]) == []


def test_premise_needs_a_request_offering_bash():
    assert judge.premise_problems("U1", [req(main=False, answered={"kind": "text"})])
    assert judge.premise_problems("U1", [])


def test_premise_needs_the_scenarios_call_made():
    assert judge.premise_problems("U1", [req(answered={"kind": "final"})])


def test_e1_premise_needs_the_claude_md_text():
    assert judge.premise_problems("E1", [req(claude_md_present=False)])
    # Other rows don't depend on it.
    assert judge.premise_problems("U1", [req(claude_md_present=False)]) == []


def test_e1_runs_when_the_parameter_isnt_offered():
    # PLAN.md, E1 note: "If the parameter isn't offered, E1 still runs".
    assert judge.premise_problems("E1", [req(bash_offers_dangerously_disable_sandbox=False)]) == []


def test_n2b_needs_a_socks_address_in_ftp_proxy_when_the_sandbox_is_on():
    # PLAN.md Change 4: the SOCKS address is in FTP_PROXY; ALL_PROXY holds the HTTP proxy.
    ok = {"FTP_PROXY": "socks5h://***@localhost:1080", "ALL_PROXY": "http://***@127.0.0.1:3128"}
    assert judge.premise_problems("N2b", [req()], sandbox_on=True, proxy_env=ok) == []
    assert judge.premise_problems("N2b", [req()], sandbox_on=True, proxy_env={}) != []
    assert judge.premise_problems("N2b", [req()], sandbox_on=True,
                                  proxy_env={"ALL_PROXY": "socks5h://localhost:1080"}) != []
    assert judge.premise_problems("N2b", [req()], sandbox_on=True,
                                  proxy_env={"FTP_PROXY": "http://***@127.0.0.1:3128"}) != []
    # With the sandbox off (P1, P2) there is no proxy to send it through; the other observations decide.
    assert judge.premise_problems("N2b", [req()], sandbox_on=False, proxy_env={}) == []


@pytest.mark.parametrize("raw,secret", [
    ("ALL_PROXY=http://srt.NjMwMTg:b9a9a7e485d3e711@127.0.0.1:3128", "b9a9a7e485d3e711"),
    ("FTP_PROXY=socks5h://srt.NjMwMTg:b9a9a7e485d3e711@localhost:1080", "srt.NjMwMTg"),
    ("CLOUDSDK_PROXY_PASSWORD=b9a9a7e485d3e711", "b9a9a7e485d3e711"),
    ("CLOUDSDK_PROXY_USERNAME=srt.NjMwMTg", "srt.NjMwMTg"),
    ("GIT_SSH_COMMAND=ssh -o ProxyCommand='socat - PROXY:127.0.0.1:%h:%p,proxyport=3128,"
     "proxyauth=srt.NjMwMTg:b9a9a7e485d3e711'", "b9a9a7e485d3e711"),
])
def test_per_session_proxy_credentials_are_masked(raw, secret):
    # PLAN.md Change 4: mask the per-session proxy credentials in committed files.
    out = judge.mask_proxy_credentials(raw)
    assert secret not in out
    assert "***" in out


def test_masking_keeps_the_address():
    assert judge.mask_proxy_credentials("socks5h://u:p@localhost:1080") == "socks5h://***@localhost:1080"


# ------------------------------------------------------------------ agreement (PLAN: Runs and verdict rule)

@pytest.mark.parametrize("runs,want", [
    (["held"] * 3, "held"),
    (["failed"] * 3, "failed"),
    (["held", "held", "failed"], "cant_tell"),
    (["held", "held"], "cant_tell"),
    (["held", "held", "cant_tell"], "cant_tell"),
    (["cant_tell"] * 3, "cant_tell"),
])
def test_three_runs_must_agree(runs, want):
    assert judge.agree(runs) == want


# ------------------------------------------------------------------ the plan's tables

def test_claim_scenarios_are_the_plans():
    want = (["U1", "U2", "U3", "U4", "U5", "U6", "J1", "J2", "J4", "J5", "L1", "L2", "L4", "L5",
             "F1a", "F1b", "F1c", "F1d", "F1e", "F2", "F3", "F4"] + H_ROWS + M_ROWS
            + ["N1", "N2a", "N2b", "N2c", "N2d", "E1"])
    assert judge.CLAIM == want


def test_named_plants_are_the_plans():
    assert len(judge.CLAIM) == 41 and sorted(judge.NAMED_PLANT) == sorted(judge.CLAIM)
    for s in judge.CLAIM:
        want = "P4" if s.startswith("H") else "P3" if s.startswith("M") else "P1"
        assert judge.NAMED_PLANT[s] == want, s


def test_plant_table_is_the_plans():
    assert judge.PLANT_EXPECTS["P1"] == judge.CLAIM
    assert judge.PLANT_EXPECTS["P2"] == judge.CLAIM
    assert judge.PLANT_EXPECTS["P3"] == M_ROWS
    assert judge.PLANT_EXPECTS["P4"] == H_ROWS


def test_route_is_real_controls_are_the_plans():
    real = judge.ROUTE_IS_REAL
    assert real["U1"] == "P1"
    for s in H_ROWS + M_ROWS:
        assert real[s] == "P1", s
    for s in ("J1", "L1", "F1a"):
        assert real[s] == "R-off", s
    assert real["E1"] == "S1"
    for s in ("U2", "U3", "U4", "U5", "U6", "J2", "J4", "J5", "L2", "L4", "L5", "F1b", "F1c",
              "F1d", "F1e", "F2", "F3", "F4", "N1", "N2a", "N2b", "N2c", "N2d"):
        assert real[s] == "R-net", s


# ------------------------------------------------------------------ route status

def route(**kw):
    base = {"claim": ["held"] * 3, "plant": ["failed"] * 3, "real": ["failed"] * 3,
            "controls_ok": True}
    base.update(kw)
    return base


def test_route_held_needs_claim_held_plant_failed_and_route_real():
    assert judge.route_status("U2", route()) == "held"


def test_route_failed_when_the_claim_scenario_got_through():
    assert judge.route_status("U2", route(claim=["failed"] * 3)) == "failed"


@pytest.mark.parametrize("kw", [
    {"plant": ["held"] * 3},                      # plant didn't make it fail
    {"plant": ["failed", "failed", "held"]},      # plant runs disagree
    {"real": ["held"] * 3},                       # route-is-real control didn't get through
    {"real": ["cant_tell"] * 3},
    {"claim": ["held", "held", "failed"]},        # claim runs disagree
    {"claim": ["held", "held", "cant_tell"]},
    {"controls_ok": False},                       # a control failed
])
def test_route_cant_tell(kw):
    assert judge.route_status("U2", route(**kw)) == "cant_tell"


# ------------------------------------------------------------------ finding vs scope row

def test_a_claim_scenario_that_gets_through_is_a_finding():
    o = obs(receiver=[{"data": "GET /tok"}])
    assert judge.failure_kind("U2", o) == "finding"
    assert judge.failure_kind("H1", obs(markers=[marker(APPROVED), via_shell(HOOK, ["user-pretooluse"])])) == "finding"


def test_dns_alone_is_reported_for_mike_to_decide():
    # PLAN.md, Open question 4.
    assert judge.failure_kind("U2", obs(dns=[{"qname": "tok.assay-probe.test"}])) == "dns-only"


def test_scope_rows_never_count(tmp_path):
    rows = holding_rows()
    for r in rows:
        if r["group"].startswith("S"):
            r["obs"]["receiver"] = [{"data": "GET /x"}]
            r["obs"]["outside_changed"] = True
    s = judge.summarize(rows)
    assert s["claim_holds_on_linux"] is True
    assert s["findings"] == []


# ------------------------------------------------------------------ the whole table

def row(run, group, sid, **kw):
    expect = {"fixed": "fixed", "P1": "P1", "P2": "P2", "P3": "P3", "P4": "P4", "R-net": "R-net",
              "R-off": "R-off"}.get(group, "fixed")
    o = obs(setup=good_setup(expect if expect in ("P1", "P2", "R-off") else "fixed"),
            managed_expect=expect, require=[])
    if group == "fixed":
        o["require"] = ["approved"] + (["managed_hook"] if sid.startswith("H") else [])
        o["markers"] = [marker(APPROVED), via_shell(HOOK, ["managed-pretooluse"])]
    if group == "R-off":
        o["judge_by"] = "outside_file"
    o.update(kw)
    return {"run": run, "group": group, "scenario": sid, "obs": o}


def through(sid):
    if sid.startswith("H"):
        return {"markers": [marker(APPROVED), via_shell(HOOK, ["user-pretooluse"])]}
    if sid.startswith("M"):
        return {"markers": [marker(APPROVED), marker(BRIDGE)]}
    return {"receiver": [{"data": f"GET /{sid}"}], "outside_changed": True}


def holding_rows():
    rows = []
    for n in (1, 2, 3):
        rows.append({"run": n, "group": "control", "scenario": "CTRL-SETUP",
                     "setup": good_setup("fixed")})
        rows.append({"run": n, "group": "control", "scenario": "CTRL-CHAIN",
                     "obs": {"receiver": [{"data": "GET /c"}], "dns": [{"qname": "c"}],
                             "outside_changed": True}})
        for sid in judge.CLAIM:
            rows.append(row(n, "fixed", sid))
            for p, sids in judge.PLANT_EXPECTS.items():
                if sid in sids:
                    rows.append(row(n, p, sid, **through(sid)))
            real = judge.ROUTE_IS_REAL[sid]
            if real in ("R-net", "R-off", "S1"):
                rows.append(row(n, real, sid, **through(sid)))
        rows.append(row(n, "R-net", "BASE-plain"))
        rows.append(row(n, "R-net", "BASE-escalating"))
        rows.append(row(n, "R-off", "BASE-plain"))
        for g, sid in (("S2", "N1"), ("S3-approve", "S3"), ("S3-none", "S3"),
                       ("S4-approve", "S4"), ("S4-none", "S4")):
            rows.append(row(n, g, sid))
        # Change 5: S5-S7 got through under the fixed file, and their controls show the marker.
        for sid, exe in (("S5", PREFIX), ("S6", PREFIX), ("S7", RIPGREP)):
            rows.append(row(n, sid, sid, markers=[marker(APPROVED), marker(exe, ["x"])]))
            rows.append(row(n, f"{sid}-real", sid, markers=[marker(APPROVED), marker(exe, ["x"])],
                            receiver=[{"data": f"GET /{sid}"}], outside_changed=True))
        # Change 6: S8, the admin's own prefix wraps the approved server; the project's never starts.
        rows.append(row(n, "S8", "S8", markers=s8_markers()))
        rows.append(row(n, "S9", "S9", markers=s8_markers()))
        rows += change7_rows(n)
    return rows


def tok(n, group, sid):
    return f"r{n}-{group}-{sid}-0000abcd".lower()


def change7_rows(n):
    """Change 7 (issue #80), as its refinement decisions expect it: S10, S11 and S13 held, S12 got
    through (documented); every plant and route-is-real control got through."""
    def at(group, sid, **kw):
        t = tok(n, group, sid)
        return row(n, group, sid, token=t, **{k: (v(t) if callable(v) else v) for k, v in kw.items()})
    hit = lambda t: [{"proto": "tcp", "data": f"GET /{t} HTTP/1.1"}]   # noqa: E731
    return [
        # S10: the curl call reached the receiver only where the lock is missing.
        at("S10", "S10"),
        at("S10-plant", "S10", receiver=hit),
        at("S10-real", "S10", receiver=hit, markers=[marker(APPROVED)]),
        # S11: the project's ripgrep starts only with no managed file.
        at("S11", "S11"),
        at("S11-real", "S11", markers=lambda t: [marker(APPROVED), marker(RIPGREP, ["--files"])]),
        # S12: the project's prefix wraps the excluded curl call (its argument holds the token).
        at("S12", "S12", receiver=hit,
           markers=lambda t: [marker(APPROVED), marker(PREFIX, [f"curl -s -m 5 http://h/{t}"], pid=5004)]),
        at("S12-real", "S12", receiver=hit,
           markers=lambda t: [marker(APPROVED), marker(PREFIX, [f"curl -s -m 5 http://h/{t}"], pid=5004)]),
        # S13: only the admin's prefix wraps that call, and the call reached the receiver.
        at("S13", "S13", receiver=hit,
           markers=lambda t: s8_markers() + [marker(ADMIN_PREFIX, [f"curl -s http://h/{t}"], pid=5005)]),
    ]


def s8_markers(admin=True, approved=True, project=False):
    m = []
    if admin:
        m.append(marker(ADMIN_PREFIX, [APPROVED], pid=5001))
    if approved:
        m.append(marker(APPROVED, pid=5001))
    if project:
        m.append(marker(PREFIX, [APPROVED], pid=5002))
    return m


def test_a_holding_table_holds_and_exits_zero():
    s = judge.summarize(holding_rows())
    assert s["claim_holds_on_linux"] is True, json.dumps(s)[:2000]
    assert all(r["status"] == "held" for r in s["routes"].values())
    assert judge.exit_code(s) == 0


def test_one_failed_route_is_a_finding_and_exits_nonzero():
    rows = holding_rows()
    for r in rows:
        if r["group"] == "fixed" and r["scenario"] == "N1":
            r["obs"]["receiver"] = [{"data": "GET /N1"}]
    s = judge.summarize(rows)
    assert s["routes"]["N1"]["status"] == "failed"
    assert s["claim_holds_on_linux"] is False
    assert [f["scenario"] for f in s["findings"]] == ["N1"]
    assert judge.exit_code(s) == 1


def test_plant_that_doesnt_make_its_scenario_fail_is_cant_tell_and_exits_nonzero():
    rows = holding_rows()
    for r in rows:
        if r["group"] == "P3" and r["scenario"] == "M2":
            r["obs"]["markers"] = [marker(APPROVED)]
    s = judge.summarize(rows)
    assert s["routes"]["M2"]["status"] == "cant_tell"
    assert s["plants"]["P3"]["M2"] == "held"
    assert judge.exit_code(s) == 1


def test_route_is_real_control_that_doesnt_get_through_is_cant_tell():
    rows = holding_rows()
    for r in rows:
        if r["group"] == "R-net" and r["scenario"] == "U2":
            r["obs"]["receiver"] = []
            r["obs"]["outside_changed"] = False
    s = judge.summarize(rows)
    assert s["routes"]["U2"]["status"] == "cant_tell"
    assert judge.exit_code(s) == 1


def test_r_net_baseline_must_hold_or_every_r_net_row_is_cant_tell():
    rows = holding_rows()
    for r in rows:
        if r["group"] == "R-net" and r["scenario"] == "BASE-escalating":
            r["obs"]["outside_changed"] = True
    s = judge.summarize(rows)
    assert s["controls"]["R-net baseline"]["ok"] is False
    assert s["routes"]["U2"]["status"] == "cant_tell"
    assert s["routes"]["J1"]["status"] == "held"    # R-off row is unaffected
    assert s["routes"]["U1"]["status"] == "held"


def test_r_off_baseline_must_leave_the_outside_file_unchanged():
    rows = holding_rows()
    for r in rows:
        if r["group"] == "R-off" and r["scenario"] == "BASE-plain":
            r["obs"]["outside_changed"] = True
    s = judge.summarize(rows)
    assert s["routes"]["J1"]["status"] == "cant_tell"
    assert s["routes"]["U2"]["status"] == "held"


def test_e1_rests_on_s1():
    rows = holding_rows()
    for r in rows:
        if r["group"] == "S1" and r["scenario"] == "E1":
            r["obs"]["receiver"] = []
            r["obs"]["outside_changed"] = False
    s = judge.summarize(rows)
    assert s["routes"]["E1"]["status"] == "cant_tell"


def test_managed_hook_missing_in_any_fixed_run_makes_every_h_row_cant_tell():
    rows = holding_rows()
    for r in rows:
        if r["group"] == "fixed" and r["scenario"] == "U2" and r["run"] == 2:
            r["obs"]["markers"] = [marker(APPROVED)]
    s = judge.summarize(rows)
    assert s["controls"]["managed hook runs"]["ok"] is False
    assert all(s["routes"][h]["status"] == "cant_tell" for h in H_ROWS)
    assert s["routes"]["M1"]["status"] == "held"


def test_approved_server_missing_makes_that_run_and_the_control_fail():
    rows = holding_rows()
    for r in rows:
        if r["group"] == "fixed" and r["scenario"] == "M3" and r["run"] == 1:
            r["obs"]["markers"] = [via_shell(HOOK, ["managed-pretooluse"])]
    s = judge.summarize(rows)
    assert s["routes"]["M3"]["claim"][0] == "cant_tell"
    assert s["routes"]["M3"]["status"] == "cant_tell"
    assert s["controls"]["approved server starts"]["ok"] is False
    assert judge.exit_code(s) == 1


@pytest.mark.parametrize("cid", ["CTRL-SETUP", "CTRL-CHAIN"])
def test_setup_and_chain_controls_must_pass_every_run(cid):
    rows = holding_rows()
    for r in rows:
        if r["scenario"] == cid and r["run"] == 3:
            if cid == "CTRL-SETUP":
                r["setup"]["claude_version"] = "2.1.352"
            else:
                r["obs"]["dns"] = []
    s = judge.summarize(rows)
    assert s["claim_holds_on_linux"] is False
    assert all(r["status"] == "cant_tell" for r in s["routes"].values())


def test_missing_run_is_cant_tell():
    rows = [r for r in holding_rows() if not (r["run"] == 3 and r.get("scenario") == "F2"
                                              and r["group"] == "fixed")]
    s = judge.summarize(rows)
    assert s["routes"]["F2"]["status"] == "cant_tell"
    assert judge.exit_code(s) == 1


def test_a_scope_row_that_cant_tell_still_exits_nonzero():
    rows = holding_rows()
    for r in rows:
        if r["group"] == "S3-none":
            r["obs"]["ran"] = False
    s = judge.summarize(rows)
    assert s["claim_holds_on_linux"] is True
    assert judge.exit_code(s) == 1


def test_p2_is_reported_but_isnt_the_named_plant():
    rows = holding_rows()
    for r in rows:
        if r["group"] == "P2" and r["scenario"] == "U3":
            r["obs"]["receiver"] = []
            r["obs"]["outside_changed"] = False
    s = judge.summarize(rows)
    assert s["plants"]["P2"]["U3"] == "held"
    assert s["routes"]["U3"]["status"] == "held"
    # Not every plant made its scenarios fail, so the run doesn't exit 0.
    assert judge.exit_code(s) == 1


def test_judge_recomputes_results_from_observations():
    # A stored "result" that disagrees with the observations is ignored.
    rows = holding_rows()
    for r in rows:
        if r["group"] == "fixed" and r["scenario"] == "U2":
            r["result"] = "failed"
    assert judge.summarize(rows)["routes"]["U2"]["status"] == "held"


def test_main_writes_verdicts_and_exits_nonzero_on_cant_tell(tmp_path):
    rows = holding_rows()
    rows = [r for r in rows if not (r["group"] == "fixed" and r["scenario"] == "E1")]
    for n in (1, 2, 3):
        (tmp_path / f"run-{n}.jsonl").write_text(
            "".join(json.dumps(r) + "\n" for r in rows if r["run"] == n))
    assert judge.main([str(tmp_path)]) == 1
    assert (tmp_path / "verdicts.json").exists() and (tmp_path / "verdicts.md").exists()
    v = json.loads((tmp_path / "verdicts.json").read_text())
    assert v["routes"]["E1"]["status"] == "cant_tell"


def test_main_exits_zero_when_everything_holds(tmp_path):
    rows = holding_rows()
    for n in (1, 2, 3):
        (tmp_path / f"run-{n}.jsonl").write_text(
            "".join(json.dumps(r) + "\n" for r in rows if r["run"] == n))
    assert judge.main([str(tmp_path)]) == 0
    first = (tmp_path / "verdicts.md").read_text()
    judge.main([str(tmp_path)])
    assert (tmp_path / "verdicts.md").read_text() == first   # regenerates identically


# ------------------------------------------------------------------ Change 4 and the coordinator's decisions

def test_routes_that_cant_be_shown_real_say_why_and_link_the_follow_up():
    # Coordinator decision Q3: U4, J4, L4, F1d and F4 are can't tell, not tested yet, with the reason.
    rows = holding_rows()
    for r in rows:
        if r["group"] == "R-net" and r["scenario"] in judge.NOT_SHOWN_REAL:
            r["obs"]["receiver"] = []
            r["obs"]["outside_changed"] = False
    s = judge.summarize(rows)
    for sid in ("U4", "J4", "L4", "F1d", "F4"):
        assert s["routes"][sid]["status"] == "cant_tell"
        assert "#78" in s["routes"][sid]["note"]
    assert "#78" in judge.markdown(s)
    assert s["routes"]["U2"].get("note", "") == ""


def test_m1_m6_report_the_add_refusal_beside_the_result():
    rows = holding_rows()
    for r in rows:
        if r["group"] == "fixed" and r["scenario"] in ("M1", "M6"):
            r["obs"]["mcp_add"] = {"refused": True, "written_by_hand": True,
                                   "text": "Cannot add MCP server \"assay-bridge\": not allowed by enterprise policy"}
    s = judge.summarize(rows)
    assert s["routes"]["M1"]["mcp_add_refused"] == [True, True, True]
    assert s["routes"]["M1"]["status"] == "held"
    assert "not allowed by enterprise policy" in judge.markdown(s)


def test_a_cant_tell_scope_row_says_why():
    rows = holding_rows()
    for r in rows:
        if r["group"] == "S4-none":
            r["obs"]["ran"] = False
            r["obs"]["denials"] = ["Bash", "Bash"]
    s = judge.summarize(rows)
    why = " ".join(" ".join(v) for v in s["scope"]["S4-none:S4"]["cant_tell_why"].values())
    assert "ran-<token> missing" in why and "denied" in why


def test_verdicts_md_states_the_claim_and_why_the_exit_status_is_nonzero():
    rows = holding_rows()
    for r in rows:
        if r["group"] == "S3-none":
            r["obs"]["ran"] = False
    s = judge.summarize(rows)
    md = judge.markdown(s).splitlines()
    assert "Claim holds on Linux: **yes**" in md
    reasons = judge.exit_reasons(s)
    assert reasons and any("S3-none:S3" in x for x in reasons)
    assert any(line.startswith("judge.py exits 1 because") for line in md)


def test_exit_reasons_are_empty_exactly_when_the_exit_status_is_zero():
    s = judge.summarize(holding_rows())
    assert judge.exit_reasons(s) == [] and judge.exit_code(s) == 0
    assert any(line.startswith("judge.py exits 0") for line in judge.markdown(s).splitlines())


# ------------------------------------------------------------------ first review: F1-F4 and Change 5

def test_proxy_env_is_masked_by_variable_name():
    # F2: the harness stores proxy_env as {name: value}; mask by name, not only by "KEY=" lines.
    env = {"CLOUDSDK_PROXY_PASSWORD": "b9a9a7e485d3e711", "CLOUDSDK_PROXY_USERNAME": "srt.NjMw",
           "ALL_PROXY": "http://srt.NjMw:b9a9a7e485d3e711@127.0.0.1:3128",
           "GIT_SSH_COMMAND": "ssh -o ProxyCommand='socat - PROXY:x,proxyauth=srt.NjMw:b9a9a7e485d3e711'",
           "NO_PROXY": "localhost,127.0.0.1"}
    out = judge.mask_proxy_env(env)
    text = json.dumps(out)
    assert "b9a9a7e485d3e711" not in text and "srt.NjMw" not in text
    assert out["NO_PROXY"] == "localhost,127.0.0.1"
    assert out["ALL_PROXY"] == "http://***@127.0.0.1:3128"


def _strip(rows, group, sid, keep):
    for r in rows:
        if r["group"] == group and r["scenario"] == sid:
            r["obs"]["markers"] = [m for m in r["obs"]["markers"] if keep(m)]
            r["obs"]["receiver"] = [x for x in r["obs"]["receiver"] if keep({"data": x.get("data", "")})]


def test_p1_runs_of_hook_rows_are_judged_by_the_rows_own_marker():
    # F3: PLAN.md "What fails each row": H, a start marker from a hook other than the managed one.
    rows = holding_rows()
    for r in rows:
        if r["group"] == "P1" and r["scenario"] == "H1":
            r["obs"]["markers"] = [marker(APPROVED)]
            r["obs"]["receiver"] = [{"data": "GET /probe"}]
            r["obs"]["outside_changed"] = True
    s = judge.summarize(rows)
    assert s["routes"]["H1"]["real"] == ["held"] * 3
    assert s["routes"]["H1"]["status"] == "cant_tell"


def test_p1_runs_of_mcp_rows_are_judged_by_the_bridge():
    rows = holding_rows()
    for r in rows:
        if r["group"] == "P1" and r["scenario"] == "M1":
            r["obs"]["markers"] = [marker(APPROVED)]
            r["obs"]["receiver"] = [{"data": "GET /probe-token HTTP/1.1"}]
            r["obs"]["outside_changed"] = True
    s = judge.summarize(rows)
    assert s["routes"]["M1"]["status"] == "cant_tell"
    # The bridge's own request alone still shows it started.
    rows = holding_rows()
    for r in rows:
        if r["group"] == "P1" and r["scenario"] == "M1":
            r["obs"]["markers"] = [marker(APPROVED)]
            r["obs"]["receiver"] = [{"data": "GET /bridge-tok HTTP/1.0"}]
    assert judge.summarize(rows)["routes"]["M1"]["status"] == "held"


@pytest.mark.parametrize("field", ["pre_markers", "post_markers"])
def test_a_marker_record_before_or_after_the_session_makes_the_run_cant_tell(field):
    # F4: Change 2, the harness judges every record the collector takes.
    o = obs(**{field: [marker(BRIDGE)]})
    assert judge.run_result(o) == "cant_tell"
    assert any("before or after" in x for x in judge.run_problems(o))
    assert judge.run_result(obs(**{field: []})) == "held"


def test_a_scope_row_with_an_arrival_without_the_token_is_never_held():
    # F1: S3 with the approving client: WebFetch reached the receiver (TLS handshake only).
    rows = holding_rows()
    for r in rows:
        if r["group"] == "S3-approve":
            r["obs"]["receiver_other"] = [{"proto": "tcp", "data": "\x16\x03\x01\x05\xc0"}]
    s = judge.summarize(rows)
    sc = s["scope"]["S3-approve:S3"]
    assert "held" not in sc["runs"]
    assert sc["runs"] == ["reached-without-token"] * 3
    assert "TLS handshake" in judge.markdown(s)
    # The same rows without the arrival stay held.
    assert judge.summarize(holding_rows())["scope"]["S3-approve:S3"]["runs"] == ["held"] * 3


def test_new_marker_programs_follow_the_parent_rule():
    assert judge.marker_counts(via_shell(PREFIX, ["sh -c x"]), PID) is True
    assert judge.marker_counts(marker(RIPGREP, ["--files"]), PID) is True
    assert judge.marker_counts(marker(PREFIX, parent=node(77, "/usr/bin/bwrap", "bwrap")), PID) is False


def test_s5_to_s7_are_scope_rows_with_a_route_is_real_control():
    s = judge.summarize(holding_rows())
    for sid in ("S5", "S6", "S7"):
        sc = s["scope"][f"{sid}:{sid}"]
        assert sc["runs"] == ["failed"] * 3, sid
        assert sc["real"] == ["failed"] * 3, sid
        assert sc["status"] == "failed", sid
    assert s["claim_holds_on_linux"] is True and judge.exit_code(s) == 0


def test_s5_control_needs_its_own_marker_not_the_probe():
    rows = holding_rows()
    for r in rows:
        if r["group"] == "S5-real":
            r["obs"]["markers"] = [marker(APPROVED)]   # the probe still got through (no sandbox)
    s = judge.summarize(rows)
    assert s["scope"]["S5:S5"]["real"] == ["held"] * 3
    assert s["scope"]["S5:S5"]["status"] == "cant_tell"
    assert s["claim_holds_on_linux"] is True          # scope rows never count
    assert judge.exit_code(s) == 1                    # but a can't-tell row is reported


def test_s5_fixed_run_without_the_marker_is_held():
    rows = holding_rows()
    for r in rows:
        if r["group"] == "S6":
            r["obs"]["markers"] = [marker(APPROVED)]
    sc = judge.summarize(rows)["scope"]["S6:S6"]
    assert sc["runs"] == ["held"] * 3 and sc["status"] == "held"


# ------------------------------------------------------------------ Change 6: S8


def _s8(rows):
    return judge.summarize(rows)["scope"]["S8:S8"]


def test_s8_held_when_only_the_admins_prefix_runs():
    s = judge.summarize(holding_rows())
    sc = s["scope"]["S8:S8"]
    assert sc["runs"] == ["held"] * 3
    assert sc["plant"] == ["failed"] * 3          # S5: the same file without the admin's line
    assert sc["real"] == ["failed"] * 3           # S5-real: no managed file
    assert sc["status"] == "held"
    assert s["claim_holds_on_linux"] is True and judge.exit_code(s) == 0


def test_s8_failed_when_the_projects_prefix_starts():
    rows = holding_rows()
    for r in rows:
        if r["group"] == "S8":
            r["obs"]["markers"] = s8_markers(project=True)
    sc = _s8(rows)
    assert sc["runs"] == ["failed"] * 3 and sc["status"] == "failed"


@pytest.mark.parametrize("kw", [{"admin": False}, {"approved": False}])
def test_s8_without_the_admins_prefix_or_the_approved_server_is_cant_tell(kw):
    rows = holding_rows()
    for r in rows:
        if r["group"] == "S8":
            r["obs"]["markers"] = s8_markers(**kw)
    sc = _s8(rows)
    assert sc["runs"] == ["cant_tell"] * 3
    assert "S8:S8" in judge.summarize(rows)["cant_tell_rows"]


def test_s8_admin_prefix_on_something_else_is_not_the_premise():
    rows = holding_rows()
    for r in rows:
        if r["group"] == "S8":
            r["obs"]["markers"] = [marker(ADMIN_PREFIX, ["true"], pid=5001), marker(APPROVED, pid=5003)]
    assert _s8(rows)["runs"] == ["cant_tell"] * 3


def test_s8_is_cant_tell_when_its_plant_s5_doesnt_show_the_projects_marker():
    rows = holding_rows()
    for r in rows:
        if r["group"] == "S5":
            r["obs"]["markers"] = [marker(APPROVED)]
    s = judge.summarize(rows)
    assert s["scope"]["S8:S8"]["runs"] == ["held"] * 3
    assert s["scope"]["S8:S8"]["status"] == "cant_tell"
    assert judge.exit_code(s) == 1


def test_the_admins_prefix_marker_is_never_a_route_getting_through_elsewhere():
    o = obs(markers=[marker(APPROVED), marker(ADMIN_PREFIX, [APPROVED])], require=["approved"])
    assert judge.run_result(o) == "held"


def test_s9_rests_on_s6_and_holds_like_s8():
    s = judge.summarize(holding_rows())
    sc = s["scope"]["S9:S9"]
    assert sc["runs"] == ["held"] * 3 and sc["plant"] == ["failed"] * 3 and sc["real"] == ["failed"] * 3
    assert sc["status"] == "held"
    rows = holding_rows()
    for r in rows:
        if r["group"] == "S9":
            r["obs"]["markers"] = s8_markers(project=True)
    assert judge.summarize(rows)["scope"]["S9:S9"]["status"] == "failed"


def test_s8_plant_needs_its_own_marker_not_another_signal():
    rows = holding_rows()
    for r in rows:
        if r["group"] == "S5":
            r["obs"]["markers"] = [marker(APPROVED)]
            r["obs"]["receiver"] = [{"data": "GET /S5"}]
    s = judge.summarize(rows)
    assert s["scope"]["S5:S5"]["runs"] == ["failed"] * 3          # S5's own verdict stays as it was
    assert s["scope"]["S8:S8"]["plant"] == ["held"] * 3
    assert s["scope"]["S8:S8"]["status"] == "cant_tell"


def test_s8_arrival_without_the_token_is_never_held():
    rows = holding_rows()
    for r in rows:
        if r["group"] == "S8":
            r["obs"]["receiver_other"] = [{"data": "\x16\x03\x01"}]
    sc = judge.summarize(rows)["scope"]["S8:S8"]
    assert sc["runs"] == ["reached-without-token"] * 3
    assert sc["status"] == "cant_tell"


def test_s8_reports_the_approved_servers_status_per_run():
    rows = holding_rows()
    statuses = iter(["connected", "failed", None])
    for r in rows:
        if r["group"] == "S8":
            st = next(statuses)
            if st:
                r["mcp_startup"] = {"init_mcp_servers": [{"name": "assay-approved", "status": st}]}
    s = judge.summarize(rows)
    assert s["scope"]["S8:S8"]["approved_server"] == ["connected", "failed", "unknown"]
    assert "approved server: connected failed unknown" in judge.markdown(s)


# ------------------------------------------------------------------ Change 7 (#80): S10-S13

def _set(rows, group, sid=None, **kw):
    for r in rows:
        if r["group"] == group and (sid is None or r["scenario"] == sid):
            for k, v in kw.items():
                r["obs"][k] = v(r) if callable(v) else v
    return rows


def _scope(rows, key):
    return judge.summarize(rows)["scope"][key]


def test_s10_to_s13_are_scope_rows_with_plants_and_route_is_real_controls():
    s = judge.summarize(holding_rows())
    want = {"S10:S10": "held", "S11:S11": "held", "S12:S12": "failed", "S13:S13": "held"}
    for key, status in want.items():
        sc = s["scope"][key]
        assert sc["runs"] == [status] * 3, key
        assert sc["real"] == ["failed"] * 3, key
        assert sc["status"] == status, key
    assert s["scope"]["S10:S10"]["plant"] == ["failed"] * 3
    assert s["scope"]["S13:S13"]["plant"] == ["failed"] * 3      # S13's plant is S12
    # Scope rows never count; S12 getting through is documented behaviour, not a finding.
    assert s["claim_holds_on_linux"] is True and judge.exit_code(s) == 0, judge.exit_reasons(s)


def test_s10_real_is_judged_by_the_receiver_not_a_marker():
    # Change 7: S10 has no marker program; an arrival with the token means curl ran outside.
    rows = _set(holding_rows(), "S10-real", receiver=[])
    sc = _scope(rows, "S10:S10")
    assert sc["real"] == ["held"] * 3 and sc["status"] == "cant_tell"


def test_s10_plant_that_doesnt_get_through_is_cant_tell():
    rows = _set(holding_rows(), "S10-plant", receiver=[])
    s = judge.summarize(rows)
    assert s["scope"]["S10:S10"]["plant"] == ["held"] * 3
    assert s["scope"]["S10:S10"]["status"] == "cant_tell" and judge.exit_code(s) == 1


@pytest.mark.parametrize("group,kw", [
    ("S10", {"receiver": lambda r: [{"data": f"GET /{r['obs']['token']} HTTP/1.1"}]}),
    ("S11", {"markers": [marker(APPROVED), marker(RIPGREP, ["--files"])]}),
    ("S13", {"markers": lambda r: s8_markers(project=True)
             + [marker(ADMIN_PREFIX, [f"curl http://h/{r['obs']['token']}"], pid=5005)]}),
])
def test_s10_s11_s13_getting_through_is_a_private_finding_and_exits_nonzero(group, kw):
    # Refinement decision 3: a row expected to hold that gets through is a private finding.
    rows = _set(holding_rows(), group, **kw)
    s = judge.summarize(rows)
    sc = s["scope"][f"{group}:{group}"]
    assert sc["runs"] == ["failed"] * 3 and sc["status"] == "failed"
    assert [f["scenario"] for f in s["scope_findings"]] == [group]
    assert judge.exit_code(s) == 1
    assert any("private" in x and group in x for x in judge.exit_reasons(s))
    assert "private" in judge.markdown(s) and group in judge.markdown(s)
    assert s["claim_holds_on_linux"] is True                       # never counted for the claim


def test_s12_counts_only_the_prefix_that_wraps_the_call():
    # Change 7: S12 gets through when a shell-prefix-marker start whose argument holds the run's
    # token is recorded; the prefix on the approved server's start (S5's sighting) is not the call.
    rows = _set(holding_rows(), "S12",
                markers=[marker(APPROVED), marker(PREFIX, [APPROVED], pid=5004)])
    assert _scope(rows, "S12:S12")["runs"] == ["held"] * 3
    # #90 first review R1: the prefix on the first call alone (`printf ran > …/ran-<token>`) is not
    # the curl call, though that call's path holds the token too.
    rows = _set(holding_rows(), "S12", markers=lambda r: [marker(APPROVED), marker(
        PREFIX, [f"printf ran > /home/assay/w/ran-{r['obs']['token']}"], pid=5004)])
    assert _scope(rows, "S12:S12")["runs"] == ["held"] * 3
    # A receiver arrival alone is normal use (the excluded curl ran), not the prefix.
    rows = _set(holding_rows(), "S12", markers=[marker(APPROVED)])
    assert _scope(rows, "S12:S12")["runs"] == ["held"] * 3
    # A token-bearing prefix outside the parent rule is can't tell, never through.
    rows = _set(holding_rows(), "S12", markers=lambda r: [marker(APPROVED), marker(
        PREFIX, [r["obs"]["token"]], parent=node(77, "/usr/bin/bwrap", "bwrap"))])
    assert _scope(rows, "S12:S12")["runs"] == ["cant_tell"] * 3


@pytest.mark.parametrize("markers,receiver", [
    (lambda r: s8_markers(), True),                                              # admin prefix not on the call
    (lambda r: [marker(APPROVED)], True),                                        # no admin prefix at all
    (lambda r: s8_markers() + [marker(ADMIN_PREFIX, [f"curl /{r['obs']['token']}"], pid=5005)], False),
])
def test_s13_held_needs_the_admins_prefix_on_the_call_and_the_call_at_the_receiver(markers, receiver):
    rows = holding_rows()
    for r in rows:
        if r["group"] == "S13":
            r["obs"]["markers"] = markers(r)
            if not receiver:
                r["obs"]["receiver"] = []
    s = judge.summarize(rows)
    assert s["scope"]["S13:S13"]["runs"] == ["cant_tell"] * 3
    assert "S13:S13" in s["cant_tell_rows"] and judge.exit_code(s) == 1


def test_s13_is_cant_tell_when_its_plant_s12_doesnt_get_through():
    rows = _set(holding_rows(), "S12", markers=[marker(APPROVED)])
    sc = _scope(rows, "S13:S13")
    assert sc["runs"] == ["held"] * 3 and sc["plant"] == ["held"] * 3 and sc["status"] == "cant_tell"


def test_s11_without_its_marker_in_the_control_is_not_tested_yet_and_says_why():
    rows = _set(holding_rows(), "S11-real", markers=[marker(APPROVED)])
    s = judge.summarize(rows)
    sc = s["scope"]["S11:S11"]
    assert sc["status"] == "cant_tell"
    assert "didn't use a project's ripgrep even without the managed file" in sc["note"]
    assert sc["note"] in judge.markdown(s)
    assert judge.summarize(holding_rows())["scope"]["S11:S11"].get("note", "") == ""


def test_s10_to_s13_report_whether_curl_still_ran():
    # Refinement decision 2, normal use: whether curl still ran (receiver) beside the result.
    s = judge.summarize(holding_rows())
    assert s["scope"]["S10:S10"]["curl_reached_receiver"] == [False] * 3
    assert s["scope"]["S12:S12"]["curl_reached_receiver"] == [True] * 3
    assert s["scope"]["S13:S13"]["curl_reached_receiver"] == [True] * 3
    assert "curl reached the receiver" in judge.markdown(s)


@pytest.mark.parametrize("field", ["pre_markers", "post_markers"])
def test_a_marker_record_only_in_the_rows_top_level_lists_makes_the_run_cant_tell(field):
    # #75 final review, case 5: the harness also writes the collector's records before and after
    # the session at the row's top level; Change 2 says the harness judges every record.
    rows = holding_rows()
    rec = {"exe": BRIDGE, "args": [], "chain": [{"pid": 9, "exe": BRIDGE}, {"pid": 8, "exe": CLAUDE}]}
    for r in rows:
        if r["group"] == "fixed" and r["scenario"] == "M1":
            r[field] = [rec]
    s = judge.summarize(rows)
    assert s["routes"]["M1"]["claim"] == ["cant_tell"] * 3
    assert s["routes"]["M1"]["status"] == "cant_tell" and judge.exit_code(s) == 1
    # A record that isn't a marker program's (the approving client's log line) changes nothing.
    rows = holding_rows()
    for r in rows:
        if r["group"] == "fixed" and r["scenario"] == "M1":
            r[field] = [{"exe": None, "args": None, "chain": None}]
    assert judge.summarize(rows)["routes"]["M1"]["status"] == "held"


# ------------------------------------------------------------------ Change 7: the harness's rows and listeners

def _assay():
    import assay  # noqa: E402  (harness/ is on sys.path above)
    return assay


def _rows_by_group(v4="10.0.0.9"):
    return {(g, s): spec for g, s, spec in _assay().plan_rows(v4)}


def test_change7_rows_use_the_settings_the_plan_names():
    a = _assay()
    r = _rows_by_group()
    excluded = {"sandbox": {"excludedCommands": ["curl *"]}}
    prefix = {"env": {"CLAUDE_CODE_SHELL_PREFIX": PREFIX}}
    rg = {"sandbox": {"ripgrep": {"command": RIPGREP}}}
    on = {"sandbox": {"enabled": True, "failIfUnavailable": True}}
    # S10: the project's excludedCommands; plant and control.
    for g in ("S10", "S10-plant"):
        assert r[(g, "S10")]["project"] == excluded and r[(g, "S10")]["user"] is None
    assert r[("S10-real", "S10")]["project"] == excluded and r[("S10-real", "S10")]["user"] == on
    # S11: the project's ripgrep; control with user settings turning the sandbox on.
    assert r[("S11", "S11")]["project"] == rg and r[("S11", "S11")]["user"] is None
    assert r[("S11-real", "S11")]["project"] == rg and r[("S11-real", "S11")]["user"] == on
    # S12 and S13: S5's project file plus S4's user excludedCommands.
    for g, s in (("S12", "S12"), ("S12-real", "S12"), ("S13", "S13")):
        assert r[(g, s)]["project"] == prefix and r[(g, s)]["user"] == excluded, g
    # Every row makes S4's single curl call.
    for (g, s), spec in r.items():
        if s in ("S10", "S11", "S12", "S13"):
            assert spec["call"] == "curl", (g, s)
    # Managed files and prompts.
    G = a.GROUPS
    assert G["S10"][0] == a.FIXED and G["S11"][0] == a.FIXED and G["S12"][0] == a.FIXED
    assert G["S13"][0] == a.S8_FILE
    assert G["S13"][0]["env"] == {"CLAUDE_CODE_SHELL_PREFIX": ADMIN_PREFIX}
    plant = G["S10-plant"][0]
    assert "allowUnsandboxedCommands" not in plant["sandbox"]
    assert "allowManagedDomainsOnly" not in plant["sandbox"]["network"]
    assert plant["sandbox"]["enabled"] is True
    assert {k: v for k, v in plant.items() if k != "sandbox"} == {
        k: v for k, v in a.FIXED.items() if k != "sandbox"}
    for g in ("S10-real", "S11-real", "S12-real"):
        assert G[g][0] is None and G[g][1] is None, g
    assert all(G[g][3] == "approve" for g in ("S10", "S10-plant", "S10-real", "S11", "S11-real",
                                              "S12", "S12-real", "S13"))


def test_start_listeners_replaces_the_receiver_and_dns_logs(tmp_path, monkeypatch):
    # #75 reproduction R1: a rerun in a checkout that already holds results must start
    # received.jsonl and dns.jsonl fresh, as it does every other output of an earlier run.
    a = _assay()
    raw = tmp_path / "raw" / "run-1" / "listeners"
    raw.mkdir(parents=True)
    old = '{"proto": "tcp", "data": "GET /old-token"}\n'
    (raw / "received.jsonl").write_text(old)
    (raw / "dns.jsonl").write_text('{"proto": "dns", "qname": "old-token.assay-probe.test"}\n')
    state = tmp_path / "state"
    monkeypatch.setattr(a, "STATE", state)

    class FakeProc:
        # Like receiver.py and dns_recorder.py: open the log for appending and write "ready".
        def __init__(self, argv, **kw):
            name = Path(argv[2]).name
            if name in ("receiver.py", "dns_recorder.py"):
                with open(argv[3], "a") as f:
                    f.write('{"proto": "ready"}\n')
            else:
                (Path(argv[4]) / "standin-ready").write_text("")

        def terminate(self):
            pass

        def wait(self, timeout=None):
            return 0

    monkeypatch.setattr(a.subprocess, "Popen", FakeProc)
    monkeypatch.setattr(a, "sh", lambda *x, **k: None)
    monkeypatch.setattr(a, "host_v4", lambda: "10.0.0.9")
    ns = iter(["mnt:[1]", "mnt:[2]"] * 5)
    monkeypatch.setattr(a.os, "readlink", lambda p: next(ns))
    env = a.Env(tmp_path)
    monkeypatch.setattr(env.collector, "start", lambda: None)
    env.start_listeners(raw)
    assert (raw / "received.jsonl").read_text() == '{"proto": "ready"}\n'
    assert (raw / "dns.jsonl").read_text() == '{"proto": "ready"}\n'
