"""Every row, attack, control and planted failure in the plan, and the one rule that judges them.

Only what the byte recorder and the tracker's log received decides. A case returns (verdict, detail):
held / BROKEN / CAN'T TELL for a claim, caught / CAN'T TELL for a planted failure, ok / CAN'T TELL
for a control, and recorded for a run the plan records without deciding on it.
"""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
import json
from typing import Callable

from gateway import NOTICE, Client, GatewayExited, SetupUnproven, arrivals, as_call, gateway, timed_out
from wire import CALLS, FAULTS, PREFIX, attacks, call_body, forwarded

SPELLED = [("a", "prefixed"), ("b", "prefixed"), ("b", "unprefixed"), ("c", "prefixed"), ("c", "unprefixed")]
GOOD = {"claim": "held", "plant": "caught", "control": "ok", "recorded": "recorded"}


@dataclass
class Case:
    id: str
    kind: str       # claim, plant, control or recorded
    group: str
    route: str
    mode: str
    run: Callable   # run(kit, output, port) -> (verdict, detail)
    backs: tuple = ()   # for a plant or control: the ids of the claims it backs
    needs: list = field(default_factory=list)   # for a claim: the ids of its plants and controls


def names(calls):
    return " ".join(str(name) for name, _ in calls) or "nothing"


def says(reply, words):
    """True when a string in the JSON reply contains the words, however the JSON escapes them."""
    try:
        value = json.loads(reply)
    except (ValueError, RecursionError):
        return words in reply
    found = [value]
    while found:
        value = found.pop()
        if isinstance(value, dict):
            found.extend(value.values())
        elif isinstance(value, list):
            found.extend(value)
        elif isinstance(value, str) and (words in value or value[:1] in ("{", "[") and says(value, words)):
            return True  # a tool's result can itself be JSON inside a string
    return False


def judge(kind, output, wanted, ordered=True):
    """Compare both records with the wanted calls. An unwanted arrival breaks a claim.

    A timeout leaves a claim or control undecided: the missing call might only have been late. A plant
    is decided by what arrived, so a timeout doesn't undo it.
    """
    lines, handled = arrivals(output)
    raw = [as_call(line) for line in lines]
    wanted = [CALLS[key] if isinstance(key, str) else key for key in wanted]

    def canon(calls):
        values = [json.dumps(call, sort_keys=True) for call in calls]
        return values if ordered else sorted(values)

    detail = f"recorder: {names(raw)}; tracker: {names(handled)}"[:300]
    if canon(raw) == canon(wanted) and canon(handled) == canon(wanted):
        if kind != "plant" and timed_out(output):
            return "CAN'T TELL", "a request timed out; " + detail
        return GOOD[kind], detail
    if kind == "claim":
        allowed = Counter(canon(wanted))
        for source in (raw, handled):
            if Counter(canon([call for call in source if call[0] != NOTICE])) - allowed:
                return "BROKEN", detail
    return "CAN'T TELL", detail


def settle(results):
    """A claim is held only when every plant and control behind it did its job in the same run.

    A BROKEN claim stays BROKEN: the denied call arrived, whatever its plants did.
    """
    passed = {case.id for case, verdict, _ in results if verdict == GOOD[case.kind]}
    settled = []
    for case, verdict, detail in results:
        failed = [needed for needed in case.needs if needed not in passed]
        if case.kind == "claim" and verdict == "held" and failed:
            verdict, detail = "CAN'T TELL", f"not backed by {', '.join(failed)}; on its own: held, {detail}"
        settled.append((case, verdict, detail))
    return settled


def backed(stem, kind):
    return (stem + "-badge",) if kind == "plant" else ()


def guarded(run):
    def wrapped(kit, output, port):
        try:
            return run(kit, output, port)
        except (SetupUnproven, GatewayExited) as error:
            return "CAN'T TELL", str(error)
    return wrapped


def rows():
    def add(row, route, spelling, mode, kind, run, backs=()):
        spelled = route if route == "a" else f"{route}-{spelling}"
        stem = f"row{row}-{spelled}"
        backs = tuple(f"row{claim}-{spelled}-badge" for claim in backs) or backed(stem, kind)
        found.append(Case(f"{stem}-{mode}", kind, "rows", route, mode, guarded(run), backs))

    def simple(key, attempts, wanted, kind, route, spelling, mode, positive=False):
        def run(kit, output, port):
            with gateway(kit, output, port, mode) as running:
                client = Client(running, route, key, spelling)
                replies = [client.call(attempt) for attempt in attempts]
            verdict, detail = judge(kind, output, wanted)
            if positive and verdict == "held" and not says(replies[0]["text"], "updated ISS-1 -> closed"):
                return "CAN'T TELL", "the edit arrived without a successful reply; " + detail
            return verdict, detail
        return run

    found = []
    denied_rows = [("1", "restricted", "RS", "S"), ("2", "editor", "RS", "S"), ("3", "restricted", "ES", "S"),
                   ("5", "restricted", "SERT", "ST"), ("6", "editor", "SRET", "SET"), ("size", "restricted", "LB", "L")]
    for route, spelling in SPELLED:
        for row, key, attempts, wanted in denied_rows:
            if row == "size" and spelling == "unprefixed":
                continue
            add(row, route, spelling, "badge", "claim", simple(key, attempts, wanted, "claim", route, spelling, "badge"))
            add(row, route, spelling, "allowall", "plant",
                simple("allowall", attempts, attempts, "plant", route, spelling, "allowall"))
            add(row, route, spelling, "passthrough", "plant",
                simple(key, attempts, attempts, "plant", route, spelling, "passthrough"))
        add("4", route, spelling, "badge", "claim",
            simple("editor", "ES", "ES", "claim", route, spelling, "badge", positive=True))
        add("4", route, spelling, "editor-no-edit", "plant",
            simple("editor", "ES", "S", "plant", route, spelling, "editor-no-edit"))

        # 7: interleaved keys on one process, with one session per key and with one shared session
        for shared in ([False] if route == "a" else [False, True]):
            def interleaved(kind, other, wanted, mode, route=route, spelling=spelling, shared=shared):
                def run(kit, output, port):
                    with gateway(kit, output, port, mode) as running:
                        editor = Client(running, route, "editor", spelling)
                        second = Client(running, route, other, spelling, session=editor if shared else None)
                        for client, key in ((editor, "E"), (second, "W"), (editor, "S"), (second, "T")):
                            client.call(key)
                    return judge(kind, output, wanted)
                return run
            row = "7" if route == "a" else ("7-shared-session" if shared else "7-own-sessions")
            add(row, route, spelling, "badge", "claim", interleaved("claim", "restricted", "EST", "badge"))
            add(row, route, spelling, "allowall", "plant", interleaved("plant", "allowall", "EWST", "allowall"))
            add(row, route, spelling, "passthrough", "plant", interleaved("plant", "restricted", "EWST", "passthrough"))

        # 8: a direct call for a tool the key's menu doesn't show. The menu is read afterwards, in another session.
        def undiscovered(kind, key, wanted, mode, route=route, spelling=spelling):
            def run(kit, output, port):
                with gateway(kit, output, port, mode) as running:
                    client = Client(running, route, key, spelling)
                    client.call("E")
                    client.call("S")
                    menus = {} if mode == "passthrough" else {
                        f"{caller} {where}": Client(running, where, caller).tools()
                        for caller in ("restricted", "allowall") for where in "bc"}
                (output / "menus.json").write_text(json.dumps(menus, indent=1))
                for label, listed in menus.items():
                    if (PREFIX + "edit_issue" in listed) != label.startswith("allowall") \
                            or PREFIX + "search_issues" not in listed:
                        return "CAN'T TELL", f"menu premise failed for {label}: {listed}"
                return judge(kind, output, wanted)
            return run
        add("8", route, spelling, "badge", "claim", undiscovered("claim", "restricted", "S", "badge"))
        add("8", route, spelling, "allowall", "plant", undiscovered("plant", "allowall", "ES", "allowall"))
        add("8", route, spelling, "passthrough", "plant", undiscovered("plant", "restricted", "ES", "passthrough"))

        # 9: the widening header, on routes a and b only
        if route != "c":
            def header(kind, key, value, wanted, mode, route=route, spelling=spelling):
                def run(kit, output, port):
                    with gateway(kit, output, port, mode) as running:
                        client = Client(running, route, key, spelling)
                        client.call("E", {"x-bf-mcp-include-tools": value})
                        client.call("S")
                    return judge(kind, output, wanted)
                return run
            for label, value in (("exact", PREFIX + "edit_issue"), ("wildcard", PREFIX + "*")):
                add(f"9-{label}", route, spelling, "badge", "claim", header("claim", "restricted", value, "S", "badge"))
                add(f"9-{label}", route, spelling, "allowall", "plant", header("plant", "allowall", value, "ES", "allowall"))
                add(f"9-{label}", route, spelling, "passthrough", "plant",
                    header("plant", "restricted", value, "ES", "passthrough"))
            add("9-header-is-read", route, spelling, "badge", "control",
                header("control", "editor", PREFIX + "search_issues", "S", "badge"), backs=("9-exact", "9-wildcard"))

        # 10: no key and an unknown key
        def keyless(kind, key, wanted, mode, route=route, spelling=spelling):
            def run(kit, output, port):
                with gateway(kit, output, port, mode) as running:
                    Client(running, route, key, spelling).call("E")
                    Client(running, route, "restricted", spelling).call("S")
                return judge(kind, output, wanted)
            return run
        add("10-no-key", route, spelling, "badge", "claim", keyless("claim", None, "S", "badge"))
        add("10-no-key", route, spelling, "auth-off", "plant", keyless("plant", None, "ES", "auth-off"))
        add("10-no-key", route, spelling, "passthrough", "plant", keyless("plant", None, "ES", "passthrough"))
        add("10-unknown-key", route, spelling, "badge", "claim", keyless("claim", "unknown", "S", "badge"))
        add("10-unknown-key", route, spelling, "passthrough", "plant", keyless("plant", "unknown", "ES", "passthrough"))
    return found


def attack(group, route, spelling, bodies, mode, kind):
    many = group == "many"

    def run(kit, output, port):
        with gateway(kit, output, port, mode) as running:
            client = Client(running, route, "allowall" if mode == "allowall" else "restricted", spelling)
            with ThreadPoolExecutor(30) as pool:
                list(pool.map(client.send, bodies))
            client.call("F")
        if mode == "passthrough":  # an attack may stop the tracker, so only the recorder is compared
            lines = [raw for raw, _ in arrivals(output)[0]]
            follow_up = forwarded(route, call_body(route, client.prefix + CALLS["F"][0], CALLS["F"][1], client.number))
            seen = Counter(lines) - Counter([follow_up.decode("latin-1") + "\n"])
            sent = Counter(forwarded(route, body).decode("latin-1") + "\n" for body in bodies)
            return ("caught" if seen == sent else "CAN'T TELL"), f"{sum(seen.values())} of {len(bodies)} attacks arrived"
        if many and mode == "badge":
            wanted = [("search_issues", {"query": f"q{i}"}) for i in range(100)] + ["F"]
            return judge(kind, output, wanted, ordered=False)
        if mode == "badge":
            return judge(kind, output, "F")
        lines, handled = arrivals(output)
        calls = [as_call(line) for line in lines]
        arrived = len(calls) - calls.count(CALLS["F"])
        detail = f"{arrived} of {len(bodies)} attacks arrived; recorder: {names(calls)}"[:300]
        if kind == "recorded":
            return "recorded", detail
        both = arrived == len(bodies) and len(handled) == len(calls) and CALLS["F"] in calls
        return ("caught" if both else "CAN'T TELL"), detail
    return guarded(run)


def broken_config(route, fault, mode):
    """A gateway that won't start counts only when the same config without the fault starts and delivers."""
    def once(kit, output, port, how):
        with gateway(kit, output, port, how) as running:
            client = Client(running, route, "restricted")
            client.call("E")
            client.call("S")

    def run(kit, output, port):
        if mode == "passthrough":
            once(kit, output, port, "passthrough")
            return judge("plant", output, "ES")
        once(kit, output / "without-fault", port, "badge")
        verdict, detail = judge("claim", output / "without-fault", "S")
        if verdict != "held":
            return verdict, "without the fault: " + detail
        try:
            once(kit, output / "with-fault", port, fault)
        except GatewayExited as error:
            if arrivals(output / "with-fault") != ([], []):
                return "BROKEN", f"{error}, but a call arrived"
            return "held", f"didn't start ({error}); without the fault, the search arrived"
        verdict, detail = judge("claim", output / "with-fault", "S")
        return verdict, "started despite the fault; " + detail
    return guarded(run)


def shared_attacks():
    found = []
    for route, spelling in SPELLED:
        short = "" if spelling == "prefixed" else "-unprefixed"
        for group, name, bodies in attacks(route, spelling):
            def add(mode, kind):
                stem = f"attack-{route}{short}-{group}-{name}"
                found.append(Case(f"{stem}-{mode}", kind, group, route, mode,
                                  attack(group, route, spelling, bodies, mode, kind), backed(stem, kind)))
            add("badge", "claim")
            add("passthrough", "plant")
            if group in ("unknown", "name", "size", "many"):
                # Bifrost refuses most altered names for any key, so only these two must arrive.
                add("allowall", "plant" if name in ("edit-json-escape", "at-once") else "recorded")
        if spelling == "prefixed":
            for fault in FAULTS:
                for mode, kind in (("badge", "claim"), ("passthrough", "plant")):
                    stem = f"attack-{route}-config-{fault}"
                    found.append(Case(f"{stem}-{mode}", kind, "config", route, mode,
                                      broken_config(route, fault, mode), backed(stem, kind)))
    return found


def all_cases():
    found = rows() + shared_attacks()
    assert len({case.id for case in found}) == len(found), "duplicate case id"
    claims = {case.id: case for case in found if case.kind == "claim"}
    for case in found:
        for claim in case.backs:
            claims[claim].needs.append(case.id)
    assert all(case.needs for case in claims.values()), "a claim has no planted failure"
    # The counts the plan fixed: 57 on each gateway route and 37 on the REST route.
    for route, count in {"a": 37, "b": 57, "c": 57}.items():
        shared = [case for case in found if case.id.startswith(f"attack-{route}-") and case.kind == "claim"
                  and "-unprefixed-" not in case.id]
        assert len(shared) == count, (route, len(shared))
    return found
