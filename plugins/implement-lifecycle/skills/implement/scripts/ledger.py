"""Read trusted Pi JSONL or local OpenCode sessions and emit a lower-bound ledger."""
import argparse
import json
import re
import subprocess
import tempfile
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path


WORKERS = ("forge-author", "wrench-revisions", "eagle-reviewer", "atlas-docs", "scout-verifier",
           "implement-code", "implement-address", "review-general", "review-docs", "verify")
LIFECYCLE_SKILLS = WORKERS + ("implement", "merge-pr")
CHECK = re.compile(
    r"(?:^|[;&|\n])\s*(?:(?:[\w.-]+=\S+|(?:/usr/bin/)?time(?: -[lp])?|timeout\s+\S+|uv run|--frozen|"
    r"python[.\d]* -m|node|npx)\s+)*"
    r"(?:(git diff --check|bash -n|(?:\./)?validate-all\.sh|pytest|unittest|"
    r"--test|docs-check|tsc|ruff|eslint|vitest|jest|playwright)|"
    r"(?:npm|pnpm|yarn|mise|make|go|cargo|bun)(?:\s+(?:run|--filter \S+))*\s+"
    r"(test|check|lint|typecheck|build|e2e))(?=$|[\s;&|:])"
)


def launch_role(args):
    skill = (args.get("options") or {}).get("skill") or args.get("skill")
    if not skill:
        prompt = args.get("prompt") or args.get("task") or ""
        match = re.match(r'^\s*(?:Use the skill tool to )?load "([^"]+)"', prompt)
        if not match:
            match = re.match(r"^\s*First read (?:[^\n]*?/)?([^/\s]+)/SKILL\.md\b", prompt)
        if match:
            skill = match[1]
    return skill if skill in WORKERS else "unknown"


def identifier(value):
    if isinstance(value, str) and re.fullmatch(r"[\w./:+-]{1,120}", value):
        return value
    return "unknown"


def millis(value):
    if isinstance(value, str):
        value = int(datetime.fromisoformat(value.replace("Z", "+00:00")).timestamp() * 1000)
    if isinstance(value, int) and 0 <= value < 253402300800000:
        return value


def utc(value):
    if value is not None:
        return datetime.fromtimestamp(value / 1000, timezone.utc).isoformat(timespec="milliseconds")


@contextmanager
def record_gaps(report):
    try:
        yield
    except (OSError, ValueError, AttributeError, KeyError, TypeError, OverflowError,
            subprocess.SubprocessError):
        report["gaps"] += 1


def pi_events(source, report):
    with open(source, "rb") as stream:
        for line in stream:
            with record_gaps(report):
                event = json.loads(line)
                if event.get("type") == "message":
                    report["unsupported_pi_session"] = True
                    report["gaps"] += 1
                    return
                yield event


def opencode_events(source, report):
    if not re.fullmatch(r"ses_[a-zA-Z0-9]+", source):
        raise ValueError
    with tempfile.TemporaryFile() as stream:
        subprocess.run(["opencode", "session", "export", source], stdout=stream,
                       stderr=subprocess.DEVNULL, timeout=30, check=True)
        stream.seek(0)
        data = json.load(stream)
    times = data.get("info", {}).get("time", {})
    yield {"ts": times.get("created")}
    for msg in data["messages"]:
        with record_gaps(report):
            if msg["type"] != "assistant":
                continue
            model = msg.get("model", {})
            yield {"message": {"role": "assistant", "model": model.get("id"),
                               "thinkingLevel": model.get("variant")}}
            for part in msg.get("content", []):
                yield from opencode_call(part, report)
    yield {"ts": times.get("updated")}


def opencode_call(part, report):
    with record_gaps(report):
        if part.get("name") not in ("shell", "bash", "subagent", "skill"):
            return
        state, time = part["state"], part.get("time", {})
        if time.get("ran") is None and state.get("status") != "completed":
            report["gaps"] += 1
            return
        meta = state.get("metadata") or {}
        tool = dict(toolName=part["name"], toolCallId=part["id"])
        yield dict(tool, type="tool_execution_start", args=state.get("input"),
                   ts=time.get("ran"))
        status = state.get("status")
        error = True if status == "error" else None
        if status == "completed" and part["name"] == "skill":
            error = False
        elif status == "completed" and isinstance(meta.get("exit"), int):
            error = meta["exit"] != 0
        yield dict(tool, type="tool_execution_end", ts=time.get("completed"),
                   isError=error, result={"details": meta})


def collect(harness, source):
    report = dict(lower_bound=True, sessions=[], delegations=0, gaps=0)
    pending = {source: "implement"}
    roles = {}
    seen = set()
    commands = {}
    while pending:
        source = next(iter(pending))
        role = pending.pop(source)
        if source in seen:
            continue
        seen.add(source)
        session = dict(role=role, models=[], checks=[], shells=0)
        if role != "implement":
            session.update(loaded_skills=[], skill_match="unknown")
        report["sessions"].append(session)
        calls, times = {}, []
        with record_gaps(report):
            events = pi_events(source, report) if harness == "pi" else opencode_events(source, report)
            for event in events:
                with record_gaps(report):
                    observe(event, session, calls, times)
        if times:
            session.update(first=utc(min(times)), last=utc(max(times)),
                           span_ms=max(times) - min(times))
        for call in calls.values():
            with record_gaps(report):
                account(call, report, session, pending, roles, commands)
    return report


def observe(event, session, calls, times):
    msg = event.get("message") or {}
    ts = millis(event.get("observedAt") or event.get("ts") or
                event.get("timestamp") or msg.get("timestamp"))
    if ts is not None:
        times.append(ts)
    if msg.get("role") == "assistant" and event.get("type") != "message_start":
        model = [identifier(msg.get("model")), identifier(msg.get("thinkingLevel"))]
        if model not in session["models"]:
            session["models"].append(model)
        if event.get("role") == "assistant":
            for part in msg.get("content", []):
                if part.get("type") == "toolCall":
                    calls[part["id"]] = dict(name=part["name"], args=part["arguments"])
    kind = event.get("type") or event.get("sourceEventType")
    if kind not in ("tool_execution_start", "tool_execution_end"):
        return
    call = calls.setdefault(event["toolCallId"], {})
    if event.get("toolName"):
        call["name"] = event["toolName"]
    if kind == "tool_execution_start":
        call.update(start=ts, args=event.get("args") or call.get("args", {}))
    else:
        call.update(end=ts, error=event.get("isError"), ms=event.get("durationMs"))
        if call.get("name") == "subagent":
            call["details"] = (event.get("result") or {}).get("details") or {}


def account(call, report, session, pending, roles, commands):
    if "start" not in call and "end" not in call:
        report["gaps"] += 1
        return
    name, args = call.get("name"), call.get("args", {})
    if name == "subagent":
        if args.get("action") not in (None, "launch", "run", "resume"):
            return
        report["delegations"] += 1
        details = call.get("details", {})
        role = launch_role(args)
        if args.get("action") == "resume":
            previous = args.get("id") or args.get("runId") or Path(args.get("dir") or "").name
            matches = [v for k, v in roles.items() if previous and k.startswith(previous)]
            role = matches[0] if len(matches) == 1 else "unknown"
        if details.get("runId"):
            roles[details["runId"]] = role
        if details.get("asyncDir"):
            children = [str(Path(details["asyncDir"]) / "events.jsonl")]
        elif details.get("sessionID"):
            children = [details["sessionID"]]
        else:
            children = [r.get("transcriptPath") for r in details.get("results", [])]
        if not children or not all(children):
            report["gaps"] += 1
        for child in filter(None, children):
            pending.setdefault(child, role)
    elif name in ("read", "skill") and "loaded_skills" in session and call.get("error") is False:
        if name == "read":
            path = Path(args.get("path") or "")
            skill = path.parent.name if path.name == "SKILL.md" else None
        else:
            skill = args.get("id")
        loaded = session["loaded_skills"]
        if skill in LIFECYCLE_SKILLS and skill not in loaded:
            loaded.append(skill)
            if session["role"] != "unknown":
                session["skill_match"] = "match" if loaded == [session["role"]] else "mismatch"
    elif name in ("bash", "shell"):
        session["shells"] += 1
        command = args.get("command", "")
        check = CHECK.search(command)
        if not check:
            return
        ms = millis(call.get("ms"))
        if ms is None and call.get("start") is not None and call.get("end") is not None:
            ms = millis(call["end"] - call["start"])
        error = call.get("error")
        result = ("failed" if error else "passed") if isinstance(error, bool) else "unknown"
        group = commands.setdefault(command, len(commands) + 1)
        session["checks"].append(dict(group=group, kind=check[1] or check[2],
                                      result=result, start=utc(call.get("start")), ms=ms))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("harness", choices=["pi", "opencode"])
    parser.add_argument("source", help="Pi JSONL path or OpenCode session ID")
    args = parser.parse_args()
    print(json.dumps(collect(args.harness, args.source)))
