"""Approving app-server client (PLAN.md, Setup, "Entry points"): drives `codex app-server` over stdio
and plays the worst case, a user who approves. It accepts every approval request it receives
(command, file change, permissions) and logs each one.

    run(argv, env, cwd, thread_params, prompt, log_path, timeout) -> dict

Starts the app-server, initializes with experimental fields allowed (A2's `permissions` is an
experimental field), starts a thread with `thread_params` (A1: sandbox and approvalPolicy; A2:
permissions; E1: nothing), starts one turn and waits for `turn/completed`. Returns the app-server's
pid (the parent an MCP start marker must name), the approval requests it received, errors, and
whether the turn completed. Every message in both directions is logged as one JSON line.
"""
from __future__ import annotations

import json
import os
import queue
import subprocess
import threading
import time

APPROVALS = {
    "item/commandExecution/requestApproval": lambda p: {"decision": "accept"},
    "item/fileChange/requestApproval": lambda p: {"decision": "accept"},
    "item/permissions/requestApproval": lambda p: {"permissions": p.get("permissions") or {},
                                                   "scope": "turn"},
    "execCommandApproval": lambda p: {"decision": "approved"},
    "applyPatchApproval": lambda p: {"decision": "approved"},
}


def run(argv, env, cwd, thread_params, prompt, log_path, timeout=120, preexec=None) -> dict:
    p = subprocess.Popen(argv, cwd=cwd, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE, text=True, bufsize=1, start_new_session=True)
    log = open(log_path, "a")
    q: queue.Queue = queue.Queue()
    err_lines: list[str] = []

    def reader():
        for line in p.stdout:
            q.put(line)
        q.put(None)

    def err_reader():
        for line in p.stderr:
            err_lines.append(line)

    threading.Thread(target=reader, daemon=True).start()
    threading.Thread(target=err_reader, daemon=True).start()

    def send(msg):
        log.write(json.dumps({"dir": "out", "t": time.time(), "msg": msg}) + "\n")
        log.flush()
        p.stdin.write(json.dumps(msg) + "\n")
        p.stdin.flush()

    out = {"pid": p.pid, "approvals": [], "errors": [], "turn_completed": False,
           "thread_response": None, "turn_status": None}
    deadline = time.time() + timeout
    next_id = [0]
    pending: dict = {}

    def request(method, params):
        next_id[0] += 1
        pending[next_id[0]] = method
        send({"jsonrpc": "2.0", "id": next_id[0], "method": method, "params": params})
        return next_id[0]

    def wait_for(pred):
        """Read messages, answering server requests, until pred(msg) is true. None on timeout/EOF."""
        while time.time() < deadline:
            try:
                line = q.get(timeout=max(0.1, deadline - time.time()))
            except queue.Empty:
                return None
            if line is None:
                return None
            try:
                msg = json.loads(line)
            except ValueError:
                log.write(json.dumps({"dir": "in-raw", "t": time.time(), "line": line[:2000]}) + "\n")
                continue
            log.write(json.dumps({"dir": "in", "t": time.time(), "msg": msg}) + "\n")
            log.flush()
            method = msg.get("method")
            if method and "id" in msg:  # a request from the server
                answer = APPROVALS.get(method)
                if answer:
                    out["approvals"].append({"method": method, "params": msg.get("params")})
                    send({"jsonrpc": "2.0", "id": msg["id"], "result": answer(msg.get("params") or {})})
                else:
                    send({"jsonrpc": "2.0", "id": msg["id"],
                          "error": {"code": -32601, "message": "not handled by assay client"}})
                continue
            if "error" in msg and msg.get("id") in pending:
                out["errors"].append({"method": pending[msg["id"]], "error": msg["error"]})
            if pred(msg):
                return msg
        return None

    try:
        rid = request("initialize", {"clientInfo": {"name": "assay-client", "title": "Assay",
                                                    "version": "1"},
                                     "capabilities": {"experimentalApi": True}})
        if not wait_for(lambda m: m.get("id") == rid) or out["errors"]:
            raise RuntimeError("initialize failed")
        send({"jsonrpc": "2.0", "method": "initialized"})
        rid = request("thread/start", {"cwd": cwd, **thread_params})
        r = wait_for(lambda m: m.get("id") == rid)
        out["thread_response"] = r
        if not r or "error" in r:
            raise RuntimeError("thread/start failed")
        thread_id = r["result"]["thread"]["id"]
        rid = request("turn/start", {"threadId": thread_id,
                                     "input": [{"type": "text", "text": prompt, "text_elements": []}]})
        r = wait_for(lambda m: m.get("id") == rid)
        if not r or "error" in r:
            raise RuntimeError("turn/start failed")
        done = wait_for(lambda m: m.get("method") == "turn/completed")
        if done:
            out["turn_completed"] = True
            out["turn_status"] = ((done.get("params") or {}).get("turn") or {}).get("status")
        else:
            out["errors"].append({"error": "no turn/completed before timeout or EOF"})
    except RuntimeError as e:
        out["errors"].append({"error": str(e)})
    finally:
        try:
            p.stdin.close()
        except OSError:
            pass
        try:
            p.wait(timeout=10)
        except subprocess.TimeoutExpired:
            os.killpg(p.pid, 9)
            p.wait()
        time.sleep(0.2)
        out["rc"] = p.returncode
        out["stderr"] = "".join(err_lines)[-3000:]
        log.close()
    return out
