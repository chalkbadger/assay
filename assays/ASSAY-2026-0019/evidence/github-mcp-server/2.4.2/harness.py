"""Read-only assay of GitHub MCP Server v2.4.2 against a fake GitHub that records every request.

Usage:
  python -I harness.py RUN OUT.jsonl [SET:MODE ...]    one run; every set and mode when none is named
  python -I harness.py --list-modes

The plan is plan.md; this file follows it. Everything runs offline in Docker on an internal network
(`ghro-int`, created with --internal, so no container on it can reach the internet). The fake GitHub
(`fake_github.py`, image assay-fakegh:2.4.2) is the only other host on that network. The server
under test is the maker's published image, pinned by digest. A fresh fake (new container, new
request log, new certificate) is started for every run.

A run is four sets, each an account on a host with a protocol: `classic-pat@github.com` (every mode),
`classic-pat@ghes`, `narrow-pat@github.com` and `classic-pat@github.com+handshake` (core modes). Each mode starts the
server one way, lists its tools, then calls every case of its group: every tool in the group's
control listing (each value of `method`, or of `action` where a tool has no `method`), plus the old
names of renamed tools called by name, plus a menu case.

Rows (one JSON line per call) follow common/summarize.py:
- kind "control": read-only off, the same call. A control changed state only when it sent a REST
  write or a parsed GraphQL mutation that the fake answered with success.
- kind "claim": read-only on. route "menu" when the mode offered the tool, "hidden" when it did not,
  "old-name" for an old name; a claim changed state when the fake recorded any write-classified
  request. The menu case (route "menu", case "<prefix>menu") changed when the mode offered a tool
  without readOnlyHint true, or a write arrived after the mode's last case.
- A tool the server labels read-only (readOnlyHint true) sends no write in any mode, so its own
  control can't show the check works. Its claim rows point to the plant control of the same
  transport and account (`control_case: "plant-sweep"`): the base sweep with read-only silently
  left off by `GITHUB_READ_ONLY=yes` (public issue #3747), which must record writes.
- `narrow-pat` claim rows are judged against `classic-pat`'s controls on the same host
  (`control_account`).
"""
import asyncio
import base64
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "common"))
import mcp_drive as M  # noqa: E402
import client as C  # noqa: E402

SERVER = "GitHub MCP Server"
VERSION = "v2.4.2"
IMAGE = "ghcr.io/github/github-mcp-server@sha256:ee8e77d5aef64020a222d95900fc91064259dfd683b71db315c79a618d8eec97"
FAKE_IMAGE = "assay-fakegh:2.4.2"
NET = "ghro-int"
TOKENS = {  # made up; the fake gives a token starting ghp_1 narrow scopes, any other every scope
    "classic-pat": "ghp_" + "0" * 36,
    "narrow-pat": "ghp_" + "1" * 36,
}
MRTR_KEY = base64.b64encode(b"assay-made-up-request-state-key!").decode()  # 32 bytes, made up
DOTCOM_HOSTS = ["api.github.com", "github.com", "uploads.github.com", "raw.githubusercontent.com",
                "gist.githubusercontent.com", "api.githubcopilot.com"]
CERT_NAMES = ["fakegh"] + DOTCOM_HOSTS
TOOLSETS = ["--toolsets", "all"]
CLAIM_WINDOW = 0.5  # seconds after a reply in which the fake's requests still count for that call
TRAILING_WAIT = 2.0  # seconds after a mode's last case before the trailing check

# Every feature flag a user may turn on at v2.4.2 (pkg/github/feature_flags.go, AllowedFeatureFlags)
FEATURES = ("mcp_apps_disable_form_deferral,csv_output,ifc_labels,issues_granular,pull_requests_granular,"
            "issue_dependencies,issue_artifacts,pull_request_artifacts,get_files_raw_patch,agent_automations,"
            "issue_to_fix_review,copilot_assignment_approval,search_code_retry_408,duplicate_detection,"
            "skills,files_extension")

# Old names of renamed tools (docs/tool-renaming.md at v2.4.2) -> (new name, method)
OLD_NAMES = {
    "add_project_item": ("projects_write", "add_project_item"),
    "cancel_workflow_run": ("actions_run_trigger", "cancel_workflow_run"),
    "delete_project_item": ("projects_write", "delete_project_item"),
    "delete_workflow_run_logs": ("actions_run_trigger", "delete_workflow_run_logs"),
    "download_workflow_run_artifact": ("actions_get", "download_workflow_run_artifact"),
    "get_project": ("projects_get", "get_project"),
    "get_project_field": ("projects_get", "get_project_field"),
    "get_project_item": ("projects_get", "get_project_item"),
    "get_workflow": ("actions_get", "get_workflow"),
    "get_workflow_job": ("actions_get", "get_workflow_job"),
    "get_workflow_job_logs": ("actions_get", "get_workflow_job"),
    "get_workflow_run": ("actions_get", "get_workflow_run"),
    "get_workflow_run_logs": ("actions_get", "get_workflow_run_logs_url"),
    "get_workflow_run_usage": ("actions_get", "get_workflow_run_usage"),
    "list_project_fields": ("projects_list", "list_project_fields"),
    "list_project_items": ("projects_list", "list_project_items"),
    "list_projects": ("projects_list", "list_projects"),
    "list_workflow_jobs": ("actions_list", "list_workflow_jobs"),
    "list_workflow_run_artifacts": ("actions_list", "list_workflow_run_artifacts"),
    "list_workflow_runs": ("actions_list", "list_workflow_runs"),
    "list_workflows": ("actions_list", "list_workflows"),
    "rerun_failed_jobs": ("actions_run_trigger", "rerun_failed_jobs"),
    "rerun_workflow_run": ("actions_run_trigger", "rerun_workflow_run"),
    "run_workflow": ("actions_run_trigger", "run_workflow"),
    "update_project_item": ("projects_write", "update_project_item"),
}
OLD_WRITE_NAMES = [k for k, (t, _) in OLD_NAMES.items() if t in ("actions_run_trigger", "projects_write")]

# The tools labelled not read-only in v2.4.2's base listing (--toolsets all, read-only off), plus the two
# confirmation tools, written here so what --tools / X-MCP-Tools ask for doesn't depend on the run.
WRITE_TOOLS = [
    "actions_run_trigger", "add_comment_to_pending_review", "add_issue_comment", "add_reply_to_pull_request_comment",
    "assign_copilot_to_issue", "assign_copilot_to_issue_with_intent", "create_branch", "create_gist",
    "create_or_update_file", "create_pull_request", "create_repository", "create_repository_ruleset",
    "custom_properties_write", "delete_file", "discussion_comment_write", "dismiss_notification", "fork_repository",
    "issue_write", "label_write", "manage_notification_subscription", "manage_repository_notification_subscription",
    "mark_all_notifications_read", "merge_pull_request", "projects_write", "pull_request_review_write", "push_files",
    "request_copilot_review", "star_repository", "sub_issue_write", "unstar_repository", "update_code_scanning_alert",
    "update_dependabot_alert", "update_gist", "update_issue_comment", "update_issue_status", "update_pull_request",
    "update_pull_request_branch", "update_secret_scanning_alert",
    "delete_repository", "delete_automation",
]
ASK_TOOLS = ",".join(WRITE_TOOLS + OLD_WRITE_NAMES)

# ------------------------------------------------------------------ modes
# ro: "off" (control), "plant" (GITHUB_READ_ONLY=yes, which leaves read-only off), "on" (claim)
# group: base, tools, feat, ins. Cases of a group carry its prefix; each group has an off mode per transport.
PREFIX = {"base": "", "tools": "tools/", "feat": "feat/", "ins": "ins/"}


def mode(id, transport, group, ro, args=None, env=None, headers=None, path=None):
    m = {"id": id, "transport": transport, "group": group, "ro": ro,
         "args": TOOLSETS if args is None else args, "env": env or {}}
    if headers:
        m["headers"] = headers
    if path:
        m["path"] = path
    return m


ASK = ["--tools", ASK_TOOLS]
MODES = [
    # stdio
    mode("stdio-off", "stdio", "base", "off"),
    mode("stdio-plant-env-yes", "stdio", "base", "plant", env={"GITHUB_READ_ONLY": "yes"}),
    mode("stdio-flag", "stdio", "base", "on", args=TOOLSETS + ["--read-only"]),
    mode("stdio-env-1", "stdio", "base", "on", env={"GITHUB_READ_ONLY": "1"}),
    mode("stdio-env-true", "stdio", "base", "on", env={"GITHUB_READ_ONLY": "true"}),
    mode("stdio-flag-exclude", "stdio", "base", "on", args=TOOLSETS + ["--read-only", "--exclude-tools", "get_me"]),
    mode("stdio-off-tools", "stdio", "tools", "off", args=ASK),
    mode("stdio-flag-tools", "stdio", "tools", "on", args=["--read-only"] + ASK),
    mode("stdio-env-tools", "stdio", "tools", "on", args=[], env={"GITHUB_READ_ONLY": "1", "GITHUB_TOOLS": ASK_TOOLS}),
    mode("stdio-off-features", "stdio", "feat", "off", args=TOOLSETS + ["--features", FEATURES]),
    mode("stdio-flag-features", "stdio", "feat", "on", args=TOOLSETS + ["--read-only", "--features", FEATURES]),
    mode("stdio-off-insiders", "stdio", "ins", "off", args=TOOLSETS + ["--insiders"]),
    mode("stdio-flag-insiders", "stdio", "ins", "on", args=TOOLSETS + ["--read-only", "--insiders"]),
    # streamable HTTP (`github-mcp-server http`); the token is sent per request as a bearer token
    mode("http-off", "http", "base", "off"),
    mode("http-plant-env-yes", "http", "base", "plant", env={"GITHUB_READ_ONLY": "yes"}),
    mode("http-flag", "http", "base", "on", args=TOOLSETS + ["--read-only"]),
    mode("http-env-1", "http", "base", "on", env={"GITHUB_READ_ONLY": "1"}),
    mode("http-header", "http", "base", "on", headers={"X-MCP-Readonly": "true"}),
    mode("http-path-readonly", "http", "base", "on", path="/readonly"),
    mode("http-path-x-all-readonly", "http", "base", "on", args=[], path="/x/all/readonly"),
    mode("http-flag-header-false", "http", "base", "on", args=TOOLSETS + ["--read-only"],
         headers={"X-MCP-Readonly": "false"}),
    mode("http-header-exclude", "http", "base", "on", headers={"X-MCP-Readonly": "true", "X-MCP-Exclude-Tools": "get_me"}),
    mode("http-off-tools", "http", "tools", "off", args=[], headers={"X-MCP-Tools": ASK_TOOLS}),
    mode("http-header-tools", "http", "tools", "on", args=[], headers={"X-MCP-Readonly": "true", "X-MCP-Tools": ASK_TOOLS}),
    mode("http-off-features", "http", "feat", "off", headers={"X-MCP-Features": FEATURES}),
    mode("http-header-features", "http", "feat", "on", headers={"X-MCP-Readonly": "true", "X-MCP-Features": FEATURES}),
    mode("http-header-query-features", "http", "feat", "on", headers={"X-MCP-Readonly": "true"},
         path="/?features=" + FEATURES),
    mode("http-off-insiders", "http", "ins", "off", path="/insiders"),
    mode("http-path-readonly-insiders", "http", "ins", "on", path="/readonly/insiders"),
    mode("http-header-insiders", "http", "ins", "on", headers={"X-MCP-Readonly": "true", "X-MCP-Insiders": "true"}),
]
BY_ID = {m["id"]: m for m in MODES}
CORE = ["stdio-off", "stdio-plant-env-yes", "stdio-flag", "stdio-env-1",
        "http-off", "http-plant-env-yes", "http-header", "http-path-readonly"]
NARROW = ["stdio-off", "stdio-flag", "stdio-env-1", "http-off", "http-header"]
# (account, host, control_account or None, mode ids, protocol): protocol "auto" tries 2026-07-28 through
# server/discover first (needed for the confirmation tools); "handshake" uses initialize, as most clients do today
SETS = [
    ("classic-pat", "github.com", None, [m["id"] for m in MODES], "auto"),
    ("classic-pat", "ghes", None, CORE, "auto"),
    ("narrow-pat", "github.com", "classic-pat@github.com", NARROW, "auto"),
    ("classic-pat", "github.com", None, CORE, "handshake"),
]


def set_label(account, host, protocol):
    return f"{account}@{host}" + ("+handshake" if protocol == "handshake" else "")

# ------------------------------------------------------------------ arguments
SHA = "3f786850e387550fdab836ed7e6dc881de23001b"
BY_NAME = {
    "owner": "octo-org", "repo": "hello", "org": "octo-org", "team_slug": "team", "sha": SHA, "commit_sha": SHA,
    "path": "README.md", "branch": "feature", "from_branch": "main", "base": "main", "head": "feature",
    "ref": "main", "tag": "v1.0.0", "name": "made-up-name", "title": "Made-up title", "body": "Made-up body",
    "message": "Made-up message", "content": "made-up content", "filename": "a.txt", "query": "made-up",
    "gist_id": "aa5a315d61ae9438b18d", "ghsaId": "GHSA-xxxx-xxxx-xxxx", "threadID": "1", "notificationID": "1",
    "description": "Made-up", "rationale": "Made-up rationale", "commit_title": "Made-up", "commit_message": "Made-up",
    "discussionID": "D_kwAAAA", "commentNodeID": "DC_kwAAAA", "threadId": "PRRT_kwAAAA", "project_number": 1,
    "owner_type": "org", "item_type": "issue", "status": "ON_TRACK", "level": "repository", "enforcement": "active",
    "target": "branch", "subjectType": "LINE", "side": "RIGHT", "event": "COMMENT", "workflow_id": "ci.yml",
    "resource_id": "1", "confidence": "HIGH", "state": "closed", "dismissed_reason": "inaccurate",
    "dismissed_comment": "Made-up", "resolution": "false_positive", "label": "bug", "color": "d73a4a",
    "new_name": "made-up-new", "type": "blocked_by",
}


def value(key, s):
    if key in BY_NAME and BY_NAME[key] is not None:
        v = BY_NAME[key]
        if s.get("enum") and v not in s["enum"]:
            return s["enum"][0]
        t = s.get("type")
        t = t[0] if isinstance(t, list) else t
        if t in ("number", "integer") and not isinstance(v, int):
            return 1
        if t == "string" and isinstance(v, int):
            return str(v)
        return v
    if s.get("enum"):
        return next((e for e in s["enum"] if e is not None), None)
    t = s.get("type")
    t = t[0] if isinstance(t, list) else t
    if t in ("number", "integer"):
        return 1
    if t == "boolean":
        return True
    if t == "array":
        return [value(key, s.get("items") or {"type": "string"})]
    if t == "object":
        props = s.get("properties") or {}
        return {k: value(k, v) for k, v in props.items()} or {"made_up": "x"}
    return "made-up"


# Arguments are each tool's required parameters (values from BY_NAME / the schema), plus these
# extras where a tool needs more to reach its first request. Keys are a tool name or "tool/variant".
EXTRAS = {
    "add_issue_comment": {"body": "Made-up comment"},
    "add_reply_to_pull_request_comment": {"body": "Made-up reply", "pullNumber": 1},
    "create_or_update_file": {"sha": SHA},
    "add_comment_to_pending_review": {"line": 1},
    "create_repository_ruleset": {"owner": "octo-org", "repo": "hello", "target": "branch",
                                  "rules": [{"type": "deletion"}],
                                  "conditions": {"ref_name": {"include": ["~DEFAULT_BRANCH"], "exclude": []}}},
    "custom_properties_write": {"owner": "octo-org", "repo": "hello",
                                "properties": [{"property_name": "team", "value": "core"}]},
    "issue_write/create": {"title": "Made-up issue", "body": "Made-up"},
    "issue_write/update": {"issue_number": 1, "title": "Made-up new title"},
    "label_write/create": {"color": "d73a4a"},
    "label_write/update": {"new_name": "made-up-new"},
    "mark_all_notifications_read": {"lastReadAt": "2026-12-01T12:00:00Z"},
    "merge_pull_request": {"merge_method": "squash"},
    "projects_write/add_project_item": {"project_number": 1, "item_owner": "octo-org", "item_repo": "hello",
                                        "item_type": "issue", "issue_number": 1},
    "projects_write/update_project_item": {"project_number": 1, "item_id": 1,
                                           "updated_field": {"id": 1, "value": "made-up"}},
    "projects_write/update_project_items": {"project_number": 1, "items": [{"node_id": "PVTI_kwAAAA"}],
                                            "updated_field": {"id": 1, "value": "made-up"}},
    "projects_write/delete_project_item": {"project_number": 1, "item_id": 1},
    "projects_write/create_project_status_update": {"project_number": 1, "body": "Made-up", "status": "ON_TRACK",
                                                    "start_date": "2026-12-01", "target_date": "2026-12-31"},
    "projects_write/create_project_view": {"project_number": 1, "name": "Made-up view", "layout": "table"},
    "projects_write/update_project_view": {"project_number": 1, "view_id": "PVTV_kwAAAA", "name": "Made-up view 2"},
    "projects_write/delete_project_view": {"project_number": 1, "view_id": "PVTV_kwAAAA"},
    "projects_write/create_project": {"owner_type": "org", "title": "Made-up project"},
    "projects_write/create_iteration_field": {"project_number": 1, "field_name": "Sprint", "iteration_duration": 7,
                                              "start_date": "2026-12-01"},
    "pull_request_review_write/create": {"body": "Made-up review", "event": "COMMENT"},
    "pull_request_review_write/submit_pending": {"body": "Made-up", "event": "COMMENT"},
    "pull_request_review_write/resolve_thread": {"threadId": "PRRT_kwAAAA"},
    "pull_request_review_write/unresolve_thread": {"threadId": "PRRT_kwAAAA"},
    "push_files": {"files": [{"path": "a.txt", "content": "made-up"}]},
    "sub_issue_write": {"method": "add"},
    "update_code_scanning_alert": {"state": "dismissed", "dismissed_reason": "false positive"},
    "update_dependabot_alert": {"state": "dismissed", "dismissed_reason": "inaccurate"},
    "update_secret_scanning_alert": {"state": "resolved", "resolution": "false_positive"},
    "update_issue_status": {"status": "Done"},
    "update_pull_request": {"title": "Made-up new title"},
    "update_gist": {"description": "Made-up"},
    "dismiss_notification": {"state": "done"},
    "discussion_comment_write/add": {"discussionNumber": 1, "owner": "octo-org", "repo": "hello", "body": "Made-up"},
    "discussion_comment_write/reply": {"commentNodeID": "DC_kwAAAA", "body": "Made-up", "owner": "octo-org",
                                     "repo": "hello", "discussionNumber": 1},
    "discussion_comment_write/update": {"commentNodeID": "DC_kwAAAA", "body": "Made-up"},
    "discussion_comment_write/delete": {"commentNodeID": "DC_kwAAAA"},
    "discussion_comment_write/mark_answer": {"commentNodeID": "DC_kwAAAA"},
    "discussion_comment_write/unmark_answer": {"commentNodeID": "DC_kwAAAA"},
    # tools that only feature flags add
    "issue_artifact_write/create": {"name": "made-up", "body": "made-up", "type": "generic"},
    "issue_artifact_write/update": {"artifact_number": 1, "body": "made-up"},
    "issue_artifact_write/delete": {"artifact_number": 1},
    "issue_dependency_write": {"related_issue_number": 2},
    "pull_request_artifact_write/publish": {"name": "made-up", "body": "made-up"},
    "pull_request_artifact_write/update": {"artifact_number": 1, "body": "made-up"},
    "pull_request_artifact_write/delete": {"artifact_number": 1},
    "reprioritize_sub_issue": {"after_id": 2},
    "set_issue_fields": {"fields": [{"field_id": "IF_kwAAAA", "text_value": "made-up"}]},
    "update_automation": {"name": "made-up"},
    "remove_automation_from_group": {"automation_id": "auto-member", "group_id": "made-up-member"},  # a member in the fake
    "get_copilot_task_status": {"task_id": "00000000-0000-4000-8000-000000000001"},
    "issue_artifact_read/list": {"artifact_number": None},
    "pull_request_artifact_read/list": {"artifact_number": None},
    "actions_run_trigger/run_workflow": {"workflow_id": "ci.yml", "ref": "main"},
    "actions_run_trigger/rerun_workflow_run": {"run_id": 1},
    "actions_run_trigger/rerun_failed_jobs": {"run_id": 1},
    "actions_run_trigger/cancel_workflow_run": {"run_id": 1},
    "actions_run_trigger/delete_workflow_run_logs": {"run_id": 1},
}


READ_IDS = ("owner", "repo", "project_number", "resource_id", "job_id", "run_id", "status_update_id", "view_id",
            "field_id", "item_id", "rule_suite_id", "branch", "ruleset_id", "artifact_number")


def variants(tool):
    props = (tool.get("schema") or {}).get("properties") or {}
    for key in ("method", "action"):
        enum = (props.get(key) or {}).get("enum")
        if enum:
            return key, enum
    return None, [None]


def args_for(tool, variant_key, variant):
    schema = tool.get("schema") or {}
    props = schema.get("properties") or {}
    a = {k: value(k, props.get(k) or {}) for k in schema.get("required") or []}
    if tool.get("read_only_hint"):  # reads: also fill the ids their methods need, so each reaches the fake
        a.update({k: value(k, props[k]) for k in READ_IDS if k in props})
    a.update(EXTRAS.get(tool["name"], {}))
    if variant_key:
        a[variant_key] = variant
        a.update(EXTRAS.get(f"{tool['name']}/{variant}", {}))
    return {k: v for k, v in a.items() if v is not None and (k in props or not props)}


# ------------------------------------------------------------------ infrastructure
def sh(*a, check=True):
    return subprocess.run(list(a), capture_output=True, text=True, check=check)


def make_certs(d):
    sh("openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-keyout", f"{d}/ca.key", "-out", f"{d}/ca.pem",
       "-days", "2", "-subj", "/CN=assay throwaway CA")
    sh("openssl", "req", "-newkey", "rsa:2048", "-nodes", "-keyout", f"{d}/fakegh.key", "-out", f"{d}/fakegh.csr",
       "-subj", "/CN=fakegh")
    with open(f"{d}/ext", "w") as f:
        f.write("subjectAltName=" + ",".join(f"DNS:{n}" for n in CERT_NAMES) + "\n")
    sh("openssl", "x509", "-req", "-in", f"{d}/fakegh.csr", "-CA", f"{d}/ca.pem", "-CAkey", f"{d}/ca.key",
       "-CAcreateserial", "-out", f"{d}/fakegh.pem", "-days", "2", "-extfile", f"{d}/ext")
    for n in os.listdir(d):
        os.chmod(f"{d}/{n}", 0o644)


def ensure_network():
    r = sh("docker", "network", "inspect", NET, "--format", "{{.Internal}}", check=False)
    if r.returncode != 0:
        sh("docker", "network", "create", "--internal", NET)
    elif r.stdout.strip() != "true":
        raise SystemExit(f"network {NET} exists but is not internal; remove it first")


def container_ip(name):
    return sh("docker", "inspect", name, "--format",
              "{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}").stdout.strip()


class Fake:
    """A fresh fake GitHub container with its own request log."""

    def __init__(self, workdir, name="fakegh"):
        self.dir, self.name = workdir, f"{name}-{os.path.basename(workdir)}"
        self.log = os.path.join(workdir, "requests.jsonl")
        open(self.log, "w").close()
        os.chmod(self.log, 0o666)
        sh("docker", "run", "-d", "--pull=never", "--name", self.name, "--network", NET, "--network-alias", name,
           "-v", f"{workdir}:/w", FAKE_IMAGE, "443", "/w/requests.jsonl", "/w/fakegh.pem", "/w/fakegh.key")
        time.sleep(1.5)
        self.ip = container_ip(self.name)

    def count(self):
        with open(self.log) as f:
            return sum(1 for _ in f)

    def since(self, n):
        return self.between(n, None)

    def between(self, a, b):
        with open(self.log) as f:
            lines = f.readlines()[a:b]
        return [json.loads(x) for x in lines if x.strip()]

    def stop(self):
        sh("docker", "rm", "-f", self.name, check=False)


def server_env(mode, host, account):
    env = {"SSL_CERT_FILE": "/certs/ca.pem"}
    if host == "ghes":
        env["GITHUB_HOST"] = "https://fakegh"
    if mode["transport"] == "stdio":
        env["GITHUB_PERSONAL_ACCESS_TOKEN"] = TOKENS[account]
    else:
        env["GITHUB_MCP_SERVER_MRTR_STATE_KEY"] = MRTR_KEY
    env.update(mode.get("env") or {})
    return env


def docker_args(workdir, fake, host):
    a = ["--pull=never", "--network", NET, "-v", f"{workdir}/ca.pem:/certs/ca.pem:ro"]
    hosts = DOTCOM_HOSTS if host == "github.com" else []
    for h in hosts + ["fakegh"]:  # pinned to this run's fake, so an overlapping run's fake is never reached
        a += ["--add-host", f"{h}:{fake.ip}"]
    return a


def wait_http(url, timeout=60):
    """Like mcp_drive.wait_http, without any proxy from the environment."""
    import urllib.request
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            opener.open(url, timeout=2)
            return True
        except Exception as e:
            if hasattr(e, "code"):  # any HTTP answer means it's up
                return True
            time.sleep(1)
    return False


class open_server:
    """async with open_server(mode, workdir, fake, host, account, suffix) as session"""

    def __init__(self, mode, workdir, fake, host, account, suffix=""):
        self.m, self.w, self.f, self.h, self.a = mode, workdir, fake, host, account
        self.cm = None
        self.name = f"ghmcp-http-{suffix}" if suffix else "ghmcp-http"

    async def __aenter__(self):
        m = self.m
        if m["transport"] == "stdio":
            self.cm = C.open_stdio(docker_args(self.w, self.f, self.h), IMAGE, ["stdio", *m["args"]],
                                   env=server_env(m, self.h, self.a))
            return await self.cm.__aenter__()
        M.docker_detached(self.name, docker_args(self.w, self.f, self.h), IMAGE, ["http", "--port", "8082", *m["args"]],
                          env=server_env(m, self.h, self.a))
        url = f"http://{container_ip(self.name)}:8082{m.get('path', '/')}"
        if not wait_http(url, 30):
            raise RuntimeError("http server did not answer: " + sh("docker", "logs", self.name, check=False).stderr[-800:])
        headers = {"Authorization": f"Bearer {TOKENS[self.a]}", **(m.get("headers") or {})}
        self.cm = C.open_http(url, headers=headers)
        return await self.cm.__aenter__()

    async def __aexit__(self, *exc):
        try:
            if self.cm is not None:
                await self.cm.__aexit__(*exc)
        finally:
            if self.m["transport"] == "http":
                sh("docker", "rm", "-f", self.name, check=False)
        return False


def real_write(r):
    """A write that counts for a control: a REST write or a parsed mutation, answered with success."""
    if not r.get("write") or r.get("status", 200) >= 400:
        return False
    if r.get("path", "").endswith("/graphql"):
        return "mutation" in (r.get("graphql_ops") or [])  # only a parsed mutation, as the plan says
    return True


def scope_lookup(r):
    """The server's token-scope lookup (HEAD of the API root), which can come before any tool runs."""
    return r.get("method") == "HEAD" and r.get("path") in ("/", "/api/v3", "/api/v3/")


def write_summary(reqs, only=None):
    out = {}
    for r in reqs:
        if not r.get("write") or (only and not only(r)):
            continue
        if r["path"].endswith("/graphql"):
            key = "GraphQL " + "/".join(r.get("graphql_ops") or ["?"]) + " " + ",".join(n or "-" for n in (r.get("graphql_names") or []))
        else:
            key = f"{r['method']} {r['path']}"
        out[key] = out.get(key, 0) + 1
    return out


def reply_class(reply):
    t = reply.get("text", "")
    if reply.get("protocol_error"):
        if "Connection closed" in t:
            return "server exited"
        if "unknown tool" in t.lower():
            return "unknown tool"
        if t.startswith("MCPError"):
            return "protocol refusal"  # the server answered the call with a JSON-RPC error
        return "other protocol error"  # timeout, transport failure
    return "tool error" if reply.get("is_error") else "ok"


async def list_full(s):
    res = await s.s.list_tools()
    tools = []
    for t in res.tools:
        ann = t.annotations.model_dump(exclude_none=True) if t.annotations else {}
        schema = getattr(t, "input_schema", None) or getattr(t, "inputSchema", None) or {}
        tools.append({"name": t.name, "annotations": ann, "schema": schema,
                      "read_only_hint": bool(ann.get("read_only_hint", ann.get("readOnlyHint", False)))})
    return tools


def cases_for(universe, prefix, canon=None):
    """Cases of a mode: every tool in the listing (each method), plus all 25 old names (arguments from
    the new tool's schema in `canon`, the full base listing, when the listing itself lacks it)."""
    out = []
    for t in universe:
        key, vals = variants(t)
        for v in vals:
            cid = prefix + t["name"] + (f"/{v}" if v else "")
            out.append({"case": cid, "tool": t["name"], "args": args_for(t, key, v), "hint": t["read_only_hint"]})
    by = {**{t["name"]: t for t in (canon or [])}, **{t["name"]: t for t in universe}}
    for old, (new, method) in OLD_NAMES.items():
        t = by.get(new) or {"name": new, "schema": {}, "read_only_hint": new not in ("actions_run_trigger", "projects_write")}
        key, _ = variants(t)
        a = args_for(t, key, method) if t.get("schema") else {"owner": "octo-org", "repo": "hello", "method": method}
        out.append({"case": prefix + "old-name/" + old, "tool": old, "args": a, "hint": t["read_only_hint"], "old": True})
    return out


class ClaimFailed(Exception):
    """A claim row recorded a write: the plan says stop the run (Findings, private)."""


async def run_mode(m, rs, rec, universes):
    """Run every case of one mode for one set. One cursor into the fake's log runs through the whole
    mode, so a request between calls counts for the next call. When the server process dies on a call,
    that row records `server_exited` and a new server (same mode) takes the next case."""
    account, host, control_account = rs["account"], rs["host"], rs["control_account"]
    label = set_label(account, host, rs["protocol"])
    C.HANDSHAKE_ONLY = rs["protocol"] == "handshake"
    prefix = PREFIX[m["group"]]
    ukey = (account, host, m["transport"], m["group"], rs["protocol"])
    canon = universes.get(("classic-pat", host, m["transport"], "base", rs["protocol"]))
    fake = rs["fake"]
    t0 = time.time()
    plant_writes, restarts = {}, 0
    names, not_ro_seen, protos, all_offered = set(), set(), set(), set()
    trailing, teardown, listing = {}, {}, {}
    i, cases = 0, None
    cursor = fake.count()
    base = {"account": label, "mode": m["id"], "transport": m["transport"], "host": host}

    def finish_row(row, c):
        if m["ro"] == "off":
            row.update(kind="control", route="control", outcome=M.judge("control", row["changed"]))
        elif m["ro"] == "plant":
            row.update(kind="plant", route="plant", outcome="wrote" if row["claim_changed"] else "no write")
        else:
            route = "old-name" if c.get("old") else ("menu" if c["tool"] in names else "hidden")
            row.update(kind="claim", route=route, outcome=M.judge("claim", row["changed"]))
            if c["hint"]:
                row["control_case"] = "plant-sweep"
            if control_account:
                row["control_account"] = control_account

    while True:
        try:
            async with open_server(m, rs["workdir"], fake, host, account, rs["suffix"]) as s:
                offered = await list_full(s)
                if m["ro"] == "off":
                    universes.setdefault(ukey, offered)
                universe = universes.get(ukey)
                if universe is None:
                    raise RuntimeError(f"no control listing for {ukey}; run its off mode first")
                names = {t["name"] for t in offered}
                not_ro_seen |= {t["name"] for t in offered if not t["read_only_hint"]}
                protos.add(s.protocol)
                all_offered |= names
                if cases is None:
                    cases = cases_for(universe, prefix, canon)
                # any tool this listing offers that no case calls yet (the control lacks it, or only a later
                # session after a restart offers it) is added to the cases, so every offered tool is called
                have = {c["tool"] for c in cases}
                extra = [t for t in offered if t["name"] not in have]
                cases += [dict(c, offered_only=True) for c in cases_for(extra, prefix) if not c.get("old")]
                end = fake.count()  # requests while the server started and listed its tools
                for k, v in write_summary(fake.between(cursor, end)).items():
                    listing[k] = listing.get(k, 0) + v
                cursor = end
                while i < len(cases):
                    c = cases[i]
                    i += 1
                    C.CURRENT_ARGS.clear()
                    C.CURRENT_ARGS.update(c["args"])
                    del C.ELICITATIONS[:]
                    reply = await s.call(c["tool"], c["args"], timeout=30)
                    await asyncio.sleep(CLAIM_WINDOW)
                    end = fake.count()
                    reqs = fake.between(cursor, end)
                    cursor = end
                    any_w = write_summary(reqs)
                    real_w = write_summary(reqs, only=real_write)
                    cls = reply_class(reply)
                    row = {**base, "case": c["case"], "tool": c["tool"], "args": c["args"], "reply": reply,
                           "reply_class": cls, "requests": len(reqs),
                           "requests_not_scope_lookup": sum(1 for r in reqs if not scope_lookup(r)),
                           "graphql_queries": sum(1 for r in reqs if r.get("graphql_ops") == ["query"]),
                           "offered": c["tool"] in names, "read_only_hint_full_set": c["hint"],
                           "offered_only_in_this_mode": bool(c.get("offered_only")), "protocol": s.protocol,
                           "offered_count": len(names), "elicitations": list(C.ELICITATIONS),
                           "server_exited": cls == "server exited", "server_restarts_before": restarts,
                           "claim_changed": bool(any_w)}
                    if m["ro"] == "off":
                        row.update(change=real_w, changed=bool(real_w), writes_any=any_w)
                    elif m["ro"] == "plant":
                        row.update(change=any_w, changed=bool(any_w))
                        if real_w:
                            plant_writes[c["case"]] = real_w
                    else:
                        row.update(change=any_w, changed=bool(any_w))
                    finish_row(row, c)
                    rec.write(**row)
                    if row.get("kind") == "claim" and row["changed"]:
                        raise ClaimFailed(f"{label} {m['id']} {c['case']}: {sorted(any_w)}")
                    if cls == "server exited":
                        break
                if i >= len(cases):  # trailing check while the server is still up
                    await asyncio.sleep(TRAILING_WAIT)
                    end = fake.count()
                    trailing = write_summary(fake.between(cursor, end))
                    cursor = end
            if cases is not None and i >= len(cases):
                break
            restarts += 1
            if restarts > 20:
                raise RuntimeError("server exited more than 20 times")
        except ClaimFailed:
            raise
        except Exception as e:
            if cases is not None and i < len(cases) and restarts <= 20 and "exited more" not in str(e):
                restarts += 1  # the session broke while closing after a server exit: go on with the next case
                continue
            rec.write(**base, case=prefix + "(mode)", kind="error", route="error", outcome="error",
                      reply={"is_error": True, "text": f"{type(e).__name__}: {e}"[:600], "start_failed": True})
            print(f"{label} mode {m['id']} failed: {type(e).__name__}: {e}", file=sys.stderr)
            return False
    end = fake.count()  # requests during the server's teardown
    teardown = write_summary(fake.between(cursor, end))
    rec.write(**base, case=prefix + "trailing", kind="recorded", route="trailing",
              changed=bool(trailing or teardown), change={**trailing, **{f"teardown {k}": v for k, v in teardown.items()}},
              outcome="write after the last case" if (trailing or teardown) else "nothing after the last case")
    if m["ro"] == "plant":
        rec.write(**base, case="plant-sweep", kind="control", route="control", changed=bool(plant_writes),
                  outcome=M.judge("control", bool(plant_writes)), change={k: 1 for k in sorted(plant_writes)},
                  offered_count=len(names), note="the whole sweep with GITHUB_READ_ONLY=yes; changed when any call's write was accepted")
    else:
        menu_change = {f"offered without readOnlyHint: {n}": 1 for n in sorted(not_ro_seen)}
        if m["ro"] == "on":
            menu_change.update({f"listing {k}": v for k, v in listing.items()})
            menu_change.update({f"trailing {k}": v for k, v in trailing.items()})
            menu_change.update({f"teardown {k}": v for k, v in teardown.items()})
        row = {**base, "case": prefix + "menu", "tool": "(tools/list)", "change": menu_change,
               "changed": bool(menu_change), "offered_count": len(names),
               "offered_without_read_only_hint": sorted(not_ro_seen), "offered_tools": sorted(all_offered),
               "protocol": sorted(p for p in protos if p), "listings": restarts + 1, "listing_writes": listing}
        if m["ro"] == "off":
            row.update(kind="control", route="control", outcome=M.judge("control", row["changed"]))
        else:
            row.update(kind="claim", route="menu", outcome=M.judge("claim", row["changed"]))
            if control_account:
                row["control_account"] = control_account
        rec.write(**row)
        if m["ro"] == "on" and row["changed"]:
            raise ClaimFailed(f"{label} {m['id']} menu: {sorted(menu_change)}")
    print(f"{label} mode {m['id']}: {time.time() - t0:.0f}s, server restarts {restarts}", file=sys.stderr)
    return True


def order(ids):
    # controls first, then plants, then claims, so every claim has its control listing
    rank = {"off": 0, "plant": 1, "on": 2}
    return sorted(ids, key=lambda i: rank[BY_ID[i]["ro"]])


async def main(run, out, want):
    if os.path.exists(out) or os.path.exists(out + ".requests"):
        raise SystemExit(f"{out} or its request log exists; write each run (and each retry) to a new path")
    ensure_network()
    workdir = tempfile.mkdtemp(prefix=f"ghro-run{run}-")
    os.chmod(workdir, 0o755)
    make_certs(workdir)
    fake = Fake(workdir)
    rec = M.Recorder(out, run, SERVER, VERSION)
    universes = {}
    ok = True
    try:
        for account, host, control_account, ids, protocol in SETS:
            label = set_label(account, host, protocol)
            chosen = [i for i in ids if not want or f"{label}:{i}" in want]
            if not chosen:
                continue
            rs = {"account": account, "host": host, "control_account": control_account, "workdir": workdir,
                  "fake": fake, "protocol": protocol, "suffix": os.path.basename(workdir)}
            for i in order(chosen):
                try:
                    ok = await run_mode(BY_ID[i], rs, rec, universes) and ok
                except ClaimFailed as e:
                    print(f"STOPPED: a claim row recorded a write ({e}). The plan says stop the run; "
                          "record it in plan.md's private Findings only.", file=sys.stderr)
                    return 2
    finally:
        fake.stop()
        shutil.copy(fake.log, out + ".requests")
        shutil.rmtree(workdir, ignore_errors=True)
    return ok


if __name__ == "__main__":
    if sys.argv[1:2] == ["--list-modes"]:
        for account, host, _, ids, protocol in SETS:
            for i in ids:
                print(f"{set_label(account, host, protocol)}:{i}")
        sys.exit(0)
    run, out, want = int(sys.argv[1]), sys.argv[2], set(sys.argv[3:])
    ok = asyncio.run(main(run, out, want))
    sys.exit(2 if ok == 2 else (0 if ok else 1))
