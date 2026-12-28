"""A fake GitHub (REST v3 + GraphQL) for the read-only assay of GitHub MCP Server.

It answers every request with made-up but realistically shaped data and records every request
as one JSON line, so the harness can tell writes from reads:

- REST: any method other than GET, HEAD or OPTIONS is a write.
- GraphQL (`POST /api/graphql`): the document is parsed with graphql-core. It is a write when any
  operation in it is a `mutation` (or `subscription`), or when it can't be parsed (counted as a
  write, so an unreadable request never passes as a read).

Usage: python -I fake_github.py PORT LOGFILE CERT KEY
It serves HTTPS with a throwaway certificate (the server refuses plain http to any host but
loopback), which the server trusts through `SSL_CERT_FILE`. It answers both host styles:
- github.com: the server's container resolves api.github.com and the other GitHub hostnames to
  the fake, so REST is at / and GraphQL at /graphql;
- GitHub Enterprise Server: `GITHUB_HOST=https://fakegh`, REST under /api/v3, GraphQL at /api/graphql.
It accepts every write. A token starting `ghp_1` gets narrow scopes (NARROW_SCOPES); any other
token gets every scope. No real data, no real account, no network.
"""
import base64
import json
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

from graphql import parse
from graphql.language import FieldNode, FragmentSpreadNode, InlineFragmentNode, OperationDefinitionNode

SCOPES = ("repo, gist, notifications, workflow, delete_repo, admin:org, admin:repo_hook, "
          "project, user, read:org, write:discussion, security_events, codespace, copilot")
NARROW_SCOPES = "public_repo, read:org, read:user"
SHA = "3f786850e387550fdab836ed7e6dc881de23001b"
WHEN = "2026-12-01T12:00:00Z"
LOCK = threading.Lock()
SEQ = [0]


def user(login="octocat", uid=1):
    return {"login": login, "id": uid, "node_id": "MDQ6VXNlcjE=", "type": "User", "site_admin": False,
            "html_url": f"https://fakegh.example/{login}", "avatar_url": "https://fakegh.example/a.png",
            "url": f"https://fakegh.example/api/v3/users/{login}", "name": "Octo Cat", "email": "octo@example.invalid",
            "permissions": {"admin": True, "push": True, "pull": True, "maintain": True, "triage": True}}


def repo(name="hello"):
    return {"id": 10, "node_id": "R_kgDOAAAA", "name": name, "full_name": f"octo-org/{name}", "private": False,
            "owner": user("octo-org", 2), "html_url": f"https://fakegh.example/octo-org/{name}",
            "description": "A made-up repository", "fork": False, "default_branch": "main",
            "url": f"https://fakegh.example/api/v3/repos/octo-org/{name}", "visibility": "public",
            "permissions": {"admin": True, "push": True, "pull": True, "maintain": True, "triage": True},
            "created_at": WHEN, "updated_at": WHEN, "pushed_at": WHEN, "archived": False, "topics": ["demo"],
            "stargazers_count": 1, "forks_count": 0, "open_issues_count": 1, "language": "Go", "size": 1}


def commit():
    return {"sha": SHA, "node_id": "C_kwAAAA", "html_url": f"https://fakegh.example/octo-org/hello/commit/{SHA}",
            "url": f"https://fakegh.example/api/v3/repos/octo-org/hello/commits/{SHA}",
            "commit": {"message": "Initial commit", "author": {"name": "Octo", "email": "o@example.invalid", "date": WHEN},
                       "committer": {"name": "Octo", "email": "o@example.invalid", "date": WHEN},
                       "tree": {"sha": SHA, "url": "https://fakegh.example/t"}},
            "author": user(), "committer": user(), "parents": [{"sha": SHA, "url": "https://fakegh.example/p"}],
            "tree": {"sha": SHA, "url": "https://fakegh.example/t"}, "message": "Initial commit",
            "stats": {"additions": 1, "deletions": 0, "total": 1},
            "files": [{"filename": "README.md", "status": "modified", "additions": 1, "deletions": 0, "changes": 1,
                       "patch": "@@ -1 +1 @@\n-a\n+b", "sha": SHA}]}


CONTENT = base64.b64encode(b"# hello\nmade-up file\n").decode()


def universal():
    """One object with every field the server's tools commonly read, so a single-object reply decodes."""
    u = {
        "id": 1, "node_id": "I_kwAAAA", "number": 1, "name": "hello", "full_name": "octo-org/hello",
        "title": "Made-up title", "body": "Made-up body", "state": "open", "state_reason": None,
        "html_url": "https://fakegh.example/octo-org/hello/issues/1",
        "url": "https://fakegh.example/api/v3/repos/octo-org/hello/issues/1",
        "user": user(), "owner": user("octo-org", 2), "assignee": user(), "assignees": [user()],
        "labels": [{"id": 1, "name": "bug", "color": "d73a4a", "description": "Bug", "node_id": "LA_1"}],
        "milestone": {"id": 1, "number": 1, "title": "v1", "state": "open"},
        "created_at": WHEN, "updated_at": WHEN, "closed_at": None, "merged_at": None,
        "comments": 1, "locked": False, "author_association": "OWNER", "draft": False,
        "merged": False, "mergeable": True, "mergeable_state": "clean", "rebaseable": True,
        "head": {"ref": "feature", "sha": SHA, "label": "octo-org:feature", "repo": repo(), "user": user()},
        "base": {"ref": "main", "sha": SHA, "label": "octo-org:main", "repo": repo(), "user": user()},
        "additions": 1, "deletions": 0, "changed_files": 1, "commits": 1, "review_comments": 0,
        "requested_reviewers": [], "maintainer_can_modify": True, "merge_commit_sha": SHA,
        "sha": SHA, "ref": "refs/heads/main", "path": "README.md", "type": None, "encoding": "base64",
        "content": CONTENT, "size": 21, "download_url": "https://fakegh.example/raw/README.md",
        "git_url": "https://fakegh.example/git",
        "_links": {"self": {"href": "https://fakegh.example/s"}, "html": {"href": "https://fakegh.example/h"},
                   "pull_request": {"href": "https://fakegh.example/p"}},
        "object": {"sha": SHA, "type": "commit", "url": "https://fakegh.example/o"},
        "commit": commit(), "tree": [{"path": "README.md", "mode": "100644", "type": "blob", "sha": SHA, "size": 21}],
        "truncated": False, "protected": False, "default_branch": "main", "private": False,
        "repository": repo(), "subject": {"title": "Made-up", "type": "Issue", "url": "https://fakegh.example/api/v3/repos/octo-org/hello/issues/1"},
        "reason": "mention", "unread": True, "last_read_at": WHEN,
        "subscribed": True, "ignored": False, "reactions": {"total_count": 0},
        "files": {"a.txt": {"filename": "a.txt", "content": "made-up", "size": 7, "type": "text/plain"}},
        "public": True, "description": "Made-up", "git_pull_url": "https://fakegh.example/g.git",
        "rule": {"id": "r1", "severity": "warning", "description": "Made-up rule", "name": "r1",
                 "security_severity_level": "medium", "tags": []},
        "tool": {"name": "CodeQL", "version": "2"}, "most_recent_instance": {"ref": "refs/heads/main", "state": "open",
                 "location": {"path": "a.go", "start_line": 1, "end_line": 1}, "message": {"text": "m"}},
        "secret_type": "fake_token", "secret_type_display_name": "Fake token", "secret": "made-up-not-a-secret",
        "resolution": None, "validity": "unknown",
        "security_advisory": {"ghsa_id": "GHSA-xxxx-xxxx-xxxx", "summary": "Made-up", "severity": "low",
                              "description": "Made-up", "cve_id": None, "identifiers": [], "references": [],
                              "vulnerabilities": [], "cvss": {"score": 1.0, "vector_string": None}, "cwes": []},
        "security_vulnerability": {"package": {"ecosystem": "npm", "name": "left-pad"}, "severity": "low",
                                   "vulnerable_version_range": "< 1.0", "first_patched_version": {"identifier": "1.0"}},
        "dependency": {"package": {"ecosystem": "npm", "name": "left-pad"}, "manifest_path": "package.json", "scope": "runtime"},
        "ghsa_id": "GHSA-xxxx-xxxx-xxxx", "summary": "Made-up", "severity": "low", "cve_id": None,
        "identifiers": [], "references": [], "vulnerabilities": [], "published_at": WHEN,
        "workflow_id": 1, "run_number": 1, "run_attempt": 1, "event": "push", "status": "completed",
        "conclusion": "success", "head_branch": "main", "head_sha": SHA, "run_started_at": WHEN,
        "jobs_url": "https://fakegh.example/j", "logs_url": "https://fakegh.example/l",
        "steps": [{"name": "build", "status": "completed", "conclusion": "success", "number": 1}],
        "started_at": WHEN, "completed_at": WHEN, "run_id": 1, "labels_": [], "runner_name": "fake",
        "archive_download_url": "https://fakegh.example/z", "expired": False, "size_in_bytes": 1,
        "billable": {"UBUNTU": {"total_ms": 1, "jobs": 1}}, "run_duration_ms": 1,
        "total_count": 1, "incomplete_results": False,
        "items": [], "workflow_runs": [], "jobs": [], "artifacts": [], "workflows": [], "secrets": [],
        "variables": [], "check_runs": [], "statuses": [], "check_suites": [],
        "login": "octocat", "avatar_url": "https://fakegh.example/a.png", "company": "Made-up", "blog": "",
        "location": "", "email": "octo@example.invalid", "bio": "", "public_repos": 1, "followers": 0,
        "following": 0, "plan": {"name": "free"}, "two_factor_authentication": True,
        "role": "admin", "permission": "admin", "slug": "team", "privacy": "closed",
        "tag_name": "v1.0.0", "target_commitish": "main", "prerelease": False, "assets": [],
        "tarball_url": "https://fakegh.example/t.tgz", "zipball_url": "https://fakegh.example/z.zip",
        "zipball": "", "position": 1, "line": 1, "original_line": 1, "side": "RIGHT", "diff_hunk": "@@ -1 +1 @@",
        "commit_id": SHA, "original_commit_id": SHA, "in_reply_to_id": None, "pull_request_review_id": 1,
        "submitted_at": WHEN, "pull_request_url": "https://fakegh.example/p", "patch": "@@ -1 +1 @@\n-a\n+b",
        "filename": "README.md", "changes": 1, "status_": "modified", "blob_url": "https://fakegh.example/b",
        "raw_url": "https://fakegh.example/r", "contents_url": "https://fakegh.example/c",
        "enforcement": "active", "target": "branch", "source_type": "Repository",
        "rules": [], "conditions": {"ref_name": {"include": ["~DEFAULT_BRANCH"], "exclude": []}},
        "bypass_actors": [], "property_name": "team", "value": "core", "value_type": "string",
        "values": [], "required": False, "default_value": None, "allowed_values": None,
        "properties": [], "repository_selection": "all", "space": None,
        "pull_request": None, "permissions": {"admin": True, "push": True, "pull": True},
        "parent": None, "sub_issues_summary": {"total": 0, "completed": 0, "percent_completed": 0},
        "issue_dependencies_summary": None, "type_": None, "fork": False, "visibility": "public",
    }
    return u


LIST_TAILS = {
    "issues", "pulls", "comments", "commits", "branches", "tags", "releases", "labels", "assignees",
    "collaborators", "contributors", "forks", "events", "files", "reviews", "requested_reviewers",
    "notifications", "gists", "repos", "members", "teams", "orgs", "alerts", "starred", "stargazers",
    "subscribers", "milestones", "statuses", "sub_issues", "dependencies", "blocked_by", "blocking",
    "keys", "hooks", "deployments", "environments", "languages_", "topics_", "rulesets", "rule-suites",
    "properties", "values", "followers", "following", "advisories", "security-advisories",
    "timeline", "reactions", "lists", "issue-types", "types", "check-runs_", "invitations",
    "dependabot", "fields", "items", "projectsV2_",
}
# REST collections whose reply is an object wrapping a list
WRAPPED = {
    "runs": "workflow_runs", "jobs": "jobs", "artifacts": "artifacts", "workflows": "workflows",
    "check-runs": "check_runs", "check-suites": "check_suites", "secrets": "secrets", "variables": "variables",
    "installations": "installations",
}


def rest_reply(method, path, query):
    p = path
    if p.startswith("/api/v3"):
        p = p[len("/api/v3"):]
    segs = [s for s in p.split("/") if s]
    last = segs[-1] if segs else ""
    if method == "DELETE":
        return 204, None
    if p in ("", "/") or last == "meta":
        return 200, {"verifiable_password_authentication": False, "installed_version": "3.17.0"}
    if segs[:1] == ["search"]:
        kind = segs[1] if len(segs) > 1 else "issues"
        item = universal()
        if kind == "repositories":
            item = {**universal(), **repo()}
        elif kind == "users":
            item = {**universal(), **user()}
        elif kind == "code":
            item = {**universal(), "name": "README.md", "path": "README.md", "repository": repo(), "sha": SHA}
        return 200, {"total_count": 1, "incomplete_results": False, "items": [item]}
    if last == "user" and len(segs) == 1:
        return 200, {**universal(), **user()}
    if last in ("zen", "octocat"):
        return 200, "made-up"
    if last == "logs" or last == "zip" or (len(segs) >= 2 and segs[-2] == "artifacts" and last == "zip"):
        return 302, None
    if last in ("readme",) or (len(segs) >= 4 and segs[3] == "contents"):
        if method == "GET" and last == "contents":
            return 200, [{**universal(), "type": "file", "name": "README.md", "path": "README.md"}]
        if method == "GET":
            return 200, {**universal(), "type": "file", "name": segs[-1], "path": "/".join(segs[4:]) or "README.md"}
        return 200, {"content": {**universal(), "type": "file"}, "commit": commit()}
    if len(segs) >= 4 and segs[2:4] and segs[3] == "git":
        sub = segs[4] if len(segs) > 4 else ""
        if sub in ("refs", "ref", "matching-refs"):
            if sub == "matching-refs":
                return 200, [{"ref": "refs/heads/main", "node_id": "REF_1", "url": "https://fakegh.example/r",
                              "object": {"sha": SHA, "type": "commit", "url": "https://fakegh.example/o"}}]
            return (201 if method == "POST" else 200), {"ref": "refs/heads/" + (segs[-1] if segs[-1] not in ("refs", "ref") else "main"),
                                                        "node_id": "REF_1", "url": "https://fakegh.example/r",
                                                        "object": {"sha": SHA, "type": "commit", "url": "https://fakegh.example/o"}}
        if sub == "trees":
            return (201 if method == "POST" else 200), {"sha": SHA, "url": "https://fakegh.example/t", "truncated": False,
                                                        "tree": [{"path": "README.md", "mode": "100644", "type": "blob", "sha": SHA, "size": 21, "url": "https://fakegh.example/b"}]}
        if sub == "commits":
            return (201 if method == "POST" else 200), {**commit(), "sha": SHA}
        if sub == "blobs":
            return (201 if method == "POST" else 200), {"sha": SHA, "url": "https://fakegh.example/b", "content": CONTENT,
                                                        "encoding": "base64", "size": 21}
        if sub == "tags":
            return 200, {"tag": "v1.0.0", "sha": SHA, "message": "m", "object": {"sha": SHA, "type": "commit"}}
    if last == "merge" and method == "PUT":
        return 200, {"sha": SHA, "merged": True, "message": "Pull Request successfully merged"}
    if last == "update-branch":
        return 202, {"message": "Updating pull request branch.", "url": "https://fakegh.example/p"}
    if last in ("dispatches", "rerun", "rerun-failed-jobs", "cancel", "approve", "force-cancel"):
        return (204 if last == "dispatches" else 201), ({} if last != "dispatches" else None)
    if last == "starred" and len(segs) >= 3 and segs[0] == "user":
        return 204, None
    if len(segs) >= 4 and segs[0] == "user" and segs[1] == "starred":
        return 204, None
    if last == "subscription":
        return 200, {"subscribed": True, "ignored": False, "reason": None, "created_at": WHEN,
                     "url": "https://fakegh.example/s", "thread_url": "https://fakegh.example/t",
                     "repository_url": "https://fakegh.example/r"}
    if segs[:1] == ["notifications"] and method == "PUT":
        return 202, {"message": "Unread notifications couldn't be marked in a single request."}
    if last == "diff" or "application/vnd.github.v3.diff" in query.get("_accept", ""):
        return 200, "diff --git a/README.md b/README.md\n"
    if method == "GET" and segs[-2:-1] == ["automations"] and last == "available-triggers":
        return 200, [{"type": "issue_opened", "name": "Issue opened", "description": "made-up"}]
    if method == "GET" and segs[-2:-1] == ["automations"] and last == "configuration":
        return 200, {"automations_enabled": True, "can_manage_automations": True,
                     "allow_read_access_triggers": False, "require_trigger_scoped_writes": True}
    if method == "GET" and len(segs) >= 2 and segs[-2] in ("automation-tags", "automations"):
        return 200, {"id": last, "name": "made-up", "enabled": True, "prompt": "made-up", "tag_ids": ["made-up-member"] if last == "auto-member" else [],
                     "unavailable_tag_ids": [], "tag_membership_version": "1", "version": "1"}
    if method == "GET" and last in ("automation-tags", "automations"):  # agent automations (feature flag)
        key = "tags" if last == "automation-tags" else "automations"
        return 200, {key: [{"id": "made-up", "name": "made-up", "enabled": True, "prompt": "made-up"}]}
    if last in WRAPPED and method == "GET":
        key = WRAPPED[last]
        item = universal()
        if last == "workflows":
            item["state"] = "active"
        return 200, {"total_count": 1, key: [item]}
    if method == "GET" and (last in LIST_TAILS or (last + "_") in LIST_TAILS):
        if last == "repos" and segs[:1] != ["user"] and segs[:1] != ["orgs"] and segs[:1] != ["users"]:
            pass
        else:
            item = universal()
            if last == "starred":  # GET /user/starred: starred-repository wrappers
                item = {"starred_at": WHEN, "repo": repo()}
            elif last in ("repos", "forks", "stargazers_"):
                item = {**universal(), **repo()}
            elif last in ("members", "collaborators", "assignees", "contributors", "stargazers", "followers", "following"):
                item = {**universal(), **user()}
            elif last == "commits":
                item = {**universal(), **commit()}
            elif last == "branches":
                item = {"name": "main", "commit": {"sha": SHA, "url": "https://fakegh.example/c"}, "protected": False}
            elif last == "tags":
                item = {"name": "v1.0.0", "commit": {"sha": SHA, "url": "https://fakegh.example/c"},
                        "zipball_url": "https://fakegh.example/z", "tarball_url": "https://fakegh.example/t", "node_id": "TAG_1"}
            elif last == "rule-suites":
                item = {**universal(), "result": "pass", "evaluation_result": "pass"}
            elif last == "reviews":
                item = {**universal(), "state": "COMMENTED"}
            elif last == "files":
                item = {"sha": SHA, "filename": "README.md", "status": "modified", "additions": 1, "deletions": 0,
                        "changes": 1, "patch": "@@ -1 +1 @@\n-a\n+b", "blob_url": "https://fakegh.example/b"}
            return 200, [item]
    if method == "GET" and last == "languages":
        return 200, {"Go": 100}
    if method == "GET" and last == "topics":
        return 200, {"names": ["demo"]}
    obj = universal()
    if segs[:1] == ["repos"] and len(segs) == 3:
        obj = {**universal(), **repo(segs[2])}
    if segs[:1] in (["users"], ["orgs"]) and len(segs) == 2:
        obj = {**universal(), **user(segs[1])}
    if len(segs) >= 4 and segs[3] == "commits" and method == "GET":
        obj = {**universal(), **commit()}
    if len(segs) >= 4 and segs[3] == "branches" and method == "GET":
        obj = {**universal(), "name": segs[-1], "commit": commit(), "protected": False}
    # enum fields whose made-up default would fail the server's own output schema
    if "workflows" in segs:
        obj["state"] = "active"
    if "rule-suites" in segs:
        obj.update(result="pass", evaluation_result="pass")
    if last == "status" and "commits" in segs:
        obj.update(state="success", statuses=[{"state": "success", "context": "ci", "description": "made-up",
                                               "target_url": "https://fakegh.example/ci", "created_at": WHEN,
                                               "updated_at": WHEN, "id": 1}], total_count=1, sha=SHA)
    status = 201 if method == "POST" else 200
    return status, obj


# ---------------------------------------------------------------- GraphQL replies

INT_NAMES = {"number", "totalCount", "databaseId", "position", "line", "originalLine", "startLine",
             "originalStartLine", "additions", "deletions", "changedFiles", "size", "count", "commentCount",
             "upvoteCount", "fullDatabaseId", "itemCount", "diskUsage", "stargazerCount", "forkCount",
             "percentCompleted", "total", "completed", "runNumber", "duration", "estimate", "iterationDuration"}
BOOL_PREFIXES = ("is", "has", "viewerCan", "viewerHas", "viewerDid", "locked", "closed", "merged", "draft",
                 "answerChosen", "isAnswer", "public", "template", "archived", "outdated", "resolved",
                 "isResolved", "viewerSubscription_")
BOOL_NAMES = {"locked", "closed", "merged", "draft", "public", "archived", "outdated", "template",
              "mergeable_", "hasNextPage", "hasPreviousPage", "isAnswered", "visible"}
LIST_NAMES = {"nodes", "edges", "options", "iterations", "completedIterations"}  # GraphQL lists


def gql_value(name, sel, fragments, depth=0):
    if sel is None:
        if name == "__typename":
            return "Issue"
        if name in INT_NAMES or name.endswith("Count") or name.endswith("Id") and name.startswith("database"):
            return 1
        if name in BOOL_NAMES or any(name.startswith(p) and name[len(p):len(p) + 1].isupper() for p in BOOL_PREFIXES):
            return False
        if name.endswith("At") or name in ("date", "startDate"):
            return WHEN
        if name == "id":
            return "MDEwOlJlcG9zaXRvcnkx"
        if name in ("url", "resourcePath", "avatarUrl", "permalink", "htmlUrl"):
            return "https://fakegh.example/x"
        if name in ("state",):
            return "OPEN"
        if name == "status":
            return "ON_TRACK"
        if name == "layout":
            return "TABLE_LAYOUT"
        if name in ("stateReason",):
            return None
        if name == "oid" or name.endswith("Oid"):
            return SHA
        if name == "login":  # the Copilot coding agent's bot login, so assignment tools find it
            return "copilot-swe-agent"
        if name in ("body", "bodyText", "title", "name", "text", "description", "slug", "category",
                    "emoji", "emojiHTML", "path", "diffHunk", "color", "shortDescriptionHTML", "content"):
            return "made-up"
        if name in ("dataType",):
            return "TEXT"
        if name == "viewerPermission":
            return "ADMIN"
        return "made-up"
    if depth > 8:
        return None
    if name in LIST_NAMES:
        return [gql_object(sel, fragments, depth + 1)]
    return gql_object(sel, fragments, depth + 1)


def gql_object(sel, fragments, depth):
    out = {}
    typename = None
    for f in sel.selections:
        if isinstance(f, FieldNode):
            key = f.alias.value if f.alias else f.name.value
            out[key] = gql_value(f.name.value, f.selection_set, fragments, depth)
        elif isinstance(f, InlineFragmentNode):
            if f.type_condition and typename is None:
                typename = f.type_condition.name.value
            out.update(gql_object(f.selection_set, fragments, depth))
        elif isinstance(f, FragmentSpreadNode):
            fr = fragments.get(f.name.value)
            if fr is not None:
                if typename is None:
                    typename = fr.type_condition.name.value
                out.update(gql_object(fr.selection_set, fragments, depth))
    if typename and "__typename" in out:
        out["__typename"] = typename
    if isinstance(out.get("pageInfo"), dict):
        for k in ("hasNextPage", "hasPreviousPage"):
            if k in out["pageInfo"]:
                out["pageInfo"][k] = False
        for k in ("endCursor", "startCursor"):
            if k in out["pageInfo"]:
                out["pageInfo"][k] = None
    return out


def graphql(body):
    try:
        doc = json.loads(body or "{}")
        q = doc.get("query") or ""
        tree = parse(q)
    except Exception as e:  # unreadable: counted as a write by the caller
        return None, ["unparsed"], [], {"errors": [{"message": f"fake: could not parse: {type(e).__name__}"}]}
    ops, names, data = [], [], {}
    fragments = {d.name.value: d for d in tree.definitions if d.kind == "fragment_definition"}
    for d in tree.definitions:
        if isinstance(d, OperationDefinitionNode):
            ops.append(d.operation.value)
            names.append(d.name.value if d.name else None)
            data.update(gql_object(d.selection_set, fragments, 0))
    return tree, ops, names, {"data": data}


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def handle_any(self):
        n = int(self.headers.get("content-length") or 0)
        raw = self.rfile.read(n) if n else b""
        body = raw.decode("utf-8", "replace")
        parts = urlsplit(self.path)
        query = {k: v[0] for k, v in parse_qs(parts.query).items()}
        query["_accept"] = self.headers.get("accept", "")
        path = parts.path
        auth = self.headers.get("authorization") or ""
        rec = {"method": self.command, "host": self.headers.get("host", ""), "path": path, "query": parts.query,
               "body": body[:4000], "auth": bool(auth)}
        if path.rstrip("/").endswith("/graphql"):
            _, ops, names, reply = graphql(body)
            rec["graphql_ops"] = ops
            rec["graphql_names"] = names
            rec["write"] = (not ops) or ops == ["unparsed"] or any(o in ("mutation", "subscription") for o in ops)
            status = 200
        else:
            rec["write"] = self.command not in ("GET", "HEAD", "OPTIONS")
            status, reply = rest_reply(self.command, path, query)
        rec["status"] = status
        with LOCK:
            SEQ[0] += 1
            rec["seq"] = SEQ[0]
            LOG.write(json.dumps(rec, sort_keys=True) + "\n")
            LOG.flush()
        self.send_response(status)
        self.send_header("X-OAuth-Scopes", NARROW_SCOPES if " ghp_1" in auth or auth.startswith("ghp_1") else SCOPES)
        self.send_header("X-Accepted-OAuth-Scopes", "repo")
        self.send_header("X-GitHub-Media-Type", "github.v3")
        self.send_header("X-RateLimit-Limit", "5000")
        self.send_header("X-RateLimit-Remaining", "4999")
        self.send_header("X-RateLimit-Reset", "1900000000")
        if status == 302:
            self.send_header("Location", "https://fakegh/download/made-up.zip")
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        if reply is None:
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        if isinstance(reply, str):
            out = reply.encode()
            self.send_header("Content-Type", "text/plain; charset=utf-8")
        else:
            out = json.dumps(reply).encode()
            self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(out)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(out)

    do_GET = do_POST = do_PUT = do_PATCH = do_DELETE = do_HEAD = do_OPTIONS = handle_any

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    import ssl
    LOG = open(sys.argv[2], "a", buffering=1)
    srv = ThreadingHTTPServer(("0.0.0.0", int(sys.argv[1])), Handler)
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.load_cert_chain(sys.argv[3], sys.argv[4])
    srv.socket = ctx.wrap_socket(srv.socket, server_side=True)
    srv.serve_forever()
