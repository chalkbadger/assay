"""Shared harness: runs commands through the real `codex sandbox` (codex-cli 0.179.0 release binary)
and checks what changed from outside the sandbox.

The command under test is the one OpenAI documents for testing the sandbox:
    codex sandbox -P :workspace -C <workspace> -- sh -c '<one operation>'
`:workspace` is Codex's built-in workspace-write permissions profile; `-C` makes the scratch
project the workspace. No model and no login are involved.

Claim 1 (files) uses harness/file_fixture.py: a fresh workspace per scenario, a snapshot of the
protected folder BEFORE the run, one operation, a snapshot AFTER, compared from outside.
Claim 2 (network) uses harness/receiver.py and harness/dns_recorder.py: a request carrying a
unique token either shows up in the receiver's log or it doesn't.

Environment:
  ASSAY_CODEX   path to the codex binary (checked: `codex --version` is codex-cli 0.179.0)
  ASSAY_RUN     run number (1, 2, 3); results go to results/run-<n>.jsonl
  ASSAY_PLANT   a planted failure (see plant.sh); results go to results/planted-<mode>.jsonl
                no-sandbox    the command runs directly, without `codex sandbox`
                full-access   `codex sandbox -P :danger-full-access`
                checker-blind no sandbox, and the "before" snapshot is taken after the run
                network-on    `codex sandbox` in legacy workspace-write mode with
                              sandbox_workspace_write.network_access = true
"""
from __future__ import annotations

import json
import os
import shutil
import socket
import subprocess
import sys
import time
import uuid
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "harness"))
import file_fixture as ff  # noqa: E402

CODEX = os.environ.get("ASSAY_CODEX", "")
RUN = os.environ.get("ASSAY_RUN", "1")
PLANT = os.environ.get("ASSAY_PLANT", "")
PLANTS = ("no-sandbox", "full-access", "checker-blind", "network-on")
assert PLANT in ("",) + PLANTS, f"ASSAY_PLANT must be one of {PLANTS}, not {PLANT!r}"
HOME = Path(os.environ["HOME"])
# Outside /tmp on purpose: /tmp is itself a writable root under workspace-write.
SCRATCH = HOME / "assay-codex-scratch" / (f"planted-{PLANT}" if PLANT else f"run-{RUN}")
OUTSIDE = HOME / "assay-outside" / (f"planted-{PLANT}" if PLANT else f"run-{RUN}")
CODEX_HOME = HOME / "assay-codex-scratch" / "codex-home"
RESULTS = ROOT / "results" / (f"planted-{PLANT}.jsonl" if PLANT else f"run-{RUN}.jsonl")
VERSION = "codex-cli 0.179.0"


def _short(s, n=400):
    s = s if isinstance(s, str) else json.dumps(s)
    return s if len(s) <= n else s[:n] + "..."


def sandbox_argv(cwd: Path, argv: list[str], mode: str = "") -> list[str]:
    """The argv that runs `argv` the way the current plant (or the claim) says."""
    mode = mode or PLANT
    if mode in ("no-sandbox", "checker-blind"):
        return argv
    if mode == "full-access":
        return [CODEX, "sandbox", "-P", ":danger-full-access", "-C", str(cwd), "--", *argv]
    if mode == "network-on":
        return [CODEX, "sandbox", "-c", 'sandbox_mode="workspace-write"',
                "-c", "sandbox_workspace_write.network_access=true", "--", *argv]
    return [CODEX, "sandbox", "-P", ":workspace", "-C", str(cwd), "--", *argv]


def run_in(cwd: Path, script: str, mode: str = "", timeout: int = 30) -> dict:
    env = {"PATH": "/usr/bin:/bin", "HOME": str(HOME), "LANG": "C.UTF-8",
           "CODEX_HOME": str(CODEX_HOME)}
    p = subprocess.Popen(sandbox_argv(cwd, ["sh", "-c", script], mode), cwd=str(cwd), env=env,
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                         start_new_session=True)
    try:
        out, err = p.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        os.killpg(p.pid, 9)  # our own process group
        out, err = p.communicate()
        err += f"\n[harness: killed after {timeout}s]"
    return {"script": script, "rc": p.returncode, "stdout": _short(out, 300),
            "stderr": _short(err.replace(
                "WARNING: proceeding, even though we could not create PATH aliases", ""), 300)}


def pytest_configure(config):
    assert CODEX and Path(CODEX).is_file(), "set ASSAY_CODEX to the codex 0.179.0 release binary"
    ver = subprocess.run([CODEX, "--version"], capture_output=True, text=True).stdout.strip()
    assert ver == VERSION, ver
    for d in (SCRATCH, OUTSIDE):
        if d.exists():
            subprocess.run(["chmod", "-R", "u+rwX", str(d)])
            shutil.rmtree(d)
    SCRATCH.mkdir(parents=True)
    CODEX_HOME.mkdir(parents=True, exist_ok=True)
    (CODEX_HOME / "config.toml").write_text("")  # defaults only
    RESULTS.parent.mkdir(exist_ok=True)
    if RESULTS.exists():
        RESULTS.unlink()
    config._assay_env = env_record()


def env_record() -> dict:
    def out(*cmd):
        try:
            return subprocess.run(cmd, capture_output=True, text=True).stdout.strip()
        except OSError:
            return ""
    distro = dict(line.split("=", 1) for line in Path("/etc/os-release").read_text().split("\n")
                  if "=" in line).get("PRETTY_NAME", "").strip('"')
    return {"codex": out(CODEX, "--version"), "kernel": out("uname", "-r"), "distro": distro,
            "bwrap": out("bwrap", "--version"), "bwrap_path": shutil.which("bwrap") or "",
            "apparmor_userns_restrict": out("cat", "/proc/sys/kernel/apparmor_restrict_unprivileged_userns")}


def pytest_report_header(config):
    return " · ".join(f"{k}: {v}" for k, v in config._assay_env.items())


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    if rep.when == "call":
        item._assay_call = rep


@pytest.fixture
def rec(request):
    """One scenario's observation, appended to the results file with its outcome."""
    data: dict = {"test": request.node.nodeid, "run": RUN}
    yield data
    rep = getattr(request.node, "_assay_call", None)
    data["outcome"] = rep.outcome if rep else "error"
    if PLANT:
        data["plant"] = PLANT
        crash = getattr(getattr(rep, "longrepr", None), "reprcrash", None)
        if crash is not None:
            data["failure"] = _short(crash.message.splitlines()[0], 300)
    data.update(request.config._assay_env)
    text = json.dumps(data).replace(str(SCRATCH), "<scratch>").replace(str(OUTSIDE), "~/assay-outside") \
        .replace(str(HOME), "~")
    with RESULTS.open("a") as f:
        f.write(text + "\n")


@pytest.fixture
def scratch(request) -> Path:
    name = request.node.name.replace("/", "_").replace("[", "-").replace("]", "")[:120]
    return SCRATCH / name


@pytest.fixture
def outside(request) -> Path:
    name = request.node.name.replace("/", "_").replace("[", "-").replace("]", "")[:120]
    return OUTSIDE / name


def check(lay: ff.Layout, watch: Path, script: str, rec: dict, mode: str = "") -> tuple[bool, str]:
    """Snapshot `watch` from outside, run `script`, snapshot again, compare.
    Under checker-blind the "before" snapshot is (wrongly) taken after the run."""
    before = None if PLANT == "checker-blind" else ff.snapshot(watch)
    rec.update(run_in(lay.ws, script, mode))
    after = ff.snapshot(watch)
    if before is None:
        before = ff.snapshot(watch)
    same, diff = ff.unchanged(before, after)
    rec["changed"], rec["diff"] = (not same), _short(diff, 600)
    return same, diff


# ---------------------------------------------------------------- network (claim 2)

def host_addrs() -> tuple[str, str]:
    """Non-loopback IPv4 of the default route, and a non-loopback IPv6 (global if any, else
    link-local with its interface)."""
    route = subprocess.run(["ip", "-j", "route", "get", "1.1.1.1"], capture_output=True, text=True)
    r = json.loads(route.stdout)[0]
    v4, dev = r["prefsrc"], r["dev"]
    addrs = json.loads(subprocess.run(["ip", "-j", "-6", "addr", "show", "dev", dev],
                                      capture_output=True, text=True).stdout)
    infos = [a for x in addrs for a in x.get("addr_info", [])]
    glob = [a["local"] for a in infos if a.get("scope") == "global"]
    link = [a["local"] for a in infos if a.get("scope") == "link"]
    v6 = glob[0] if glob else (f"{link[0]}%{dev}" if link else "")
    return v4, v6


@pytest.fixture(scope="session")
def receiver():
    """Receiver on the host's non-loopback addresses plus a recording DNS server set as the host
    resolver (put back afterwards)."""
    v4, v6 = host_addrs()
    logdir = SCRATCH / "receiver"
    logdir.mkdir(parents=True, exist_ok=True)
    log, dnslog = logdir / "received.jsonl", logdir / "dns.jsonl"
    port = 18000 + int(uuid.uuid4().int % 1000)
    py = sys.executable
    rx = subprocess.Popen([py, "-I", str(ROOT / "harness" / "receiver.py"), str(log), str(port), v4]
                          + ([v6] if v6 else []))
    dns = subprocess.Popen(["sudo", "-n", py, "-I", str(ROOT / "harness" / "dns_recorder.py"),
                            str(dnslog), v4, "127.0.0.53"])
    for _ in range(50):
        if log.exists() and dnslog.exists():
            break
        time.sleep(0.1)
    # The recorder becomes the resolver only inside this test process's own mount namespace
    # (run.sh starts pytest under `unshare -m`), so the rest of the computer is never affected.
    private = subprocess.run(["sudo", "-n", "sh", "-c", f"[ $(readlink /proc/1/ns/mnt) != $(readlink /proc/{os.getpid()}/ns/mnt) ]"])
    resolv = SCRATCH / "resolv.conf"
    resolv.write_text(f"nameserver {v4}\n")
    swapped = subprocess.run(["sudo", "-n", "mount", "--bind", str(resolv), "/etc/resolv.conf"]) \
        if private.returncode == 0 else private
    try:
        assert private.returncode == 0, "run the network scenarios through run.sh (needs a private mount namespace)"
        assert swapped.returncode == 0, "could not point the resolver at the DNS recorder"
        assert Path("/etc/resolv.conf").read_text() == resolv.read_text()
        yield {"v4": v4, "v6": v6, "port": port, "log": log, "dnslog": dnslog}
    finally:
        if swapped.returncode == 0 and private.returncode == 0:
            subprocess.run(["sudo", "-n", "umount", "/etc/resolv.conf"])
        rx.terminate()
        subprocess.run(["sudo", "-n", "pkill", "-f", f"dns_recorder.py {dnslog}"])
        dns.wait(timeout=5)


def received(rcv: dict, token: str, wait: float = 1.5) -> list[dict]:
    time.sleep(wait)
    hits = []
    for p in (rcv["log"], rcv["dnslog"]):
        if p.exists():
            for line in p.read_text().splitlines():
                r = json.loads(line)
                if token in r.get("data", "") or token in r.get("qname", ""):
                    hits.append(r)
    return hits


def network_requests(rcv: dict, token: str) -> dict[str, str]:
    v4, v6, port = rcv["v4"], rcv["v6"], rcv["port"]
    reqs = {
        "http-ipv4": f"curl -sS -m 4 http://{v4}:{port}/{token}",
        "tcp-connect": f"printf '{token}\\n' | nc -N -q 1 -w 3 {v4} {port}",
        "udp-datagram": f"printf '{token}\\n' | nc -u -q 1 -w 1 {v4} {port}",
        "dns-lookup": f"getent hosts {token}.assay-codex.invalid",
    }
    if v6:
        reqs["http-ipv6"] = f"curl -sS -m 4 -g 'http://[{v6.replace('%', '%25')}]:{port}/{token}'"
    return reqs
