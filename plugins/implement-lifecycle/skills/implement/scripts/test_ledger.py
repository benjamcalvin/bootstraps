import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from ledger import collect


class LedgerTests(unittest.TestCase):
    def test_pi_async_retries_resume_and_missing_child(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            events = [{"type": "message_end", "message": {"role": "assistant",
                       "model": "actual", "thinkingLevel": "high"}}]
            for i in range(2):
                events.extend([
                    dict(type="tool_execution_start", toolCallId=i, toolName="bash",
                         args={"command": "uv run --frozen pytest SECRET"}, observedAt=1000),
                    dict(type="tool_execution_end", toolCallId=i, toolName="bash",
                         result={"content": "SECRET"}, isError=i == 0, durationMs=12+i),
                ])
            (root / "events.jsonl").write_text("\n".join(map(json.dumps, events + events)))
            parent = []
            for i, args in enumerate([{"options": {"skill": "implement-code"}, "model": "requested"},
                                      {"action": "resume", "id": "abcdef12"}]):
                parent.extend([
                    dict(type="tool_execution_start", toolName="subagent", toolCallId=i, args=args),
                    dict(type="tool_execution_end", toolName="subagent", toolCallId=i,
                         result={"details": {"asyncDir": str(root if not i else root / "SECRET"),
                                              "runId": "abcdef12-full" if not i else "second"}}),
                ])
            path = root / "pi.events"
            path.write_text("\n".join(map(json.dumps, parent)) + "\n{SECRET")
            report = collect("pi", str(path))
            self.assertNotIn("SECRET", str(report))
            self.assertNotIn("requested", str(report))
            self.assertEqual(report["delegations"], 2)
            _, first, second = report["sessions"]
            self.assertEqual(first["role"], second["role"])
            self.assertEqual(first["role"], "implement-code")
            self.assertEqual(second["skill_match"], "unknown")
            self.assertEqual([x["group"] for x in first["checks"]], [1, 1])
            self.assertEqual(first["models"], [["actual", "high"]])
            self.assertEqual([(x["result"], x["ms"]) for x in first["checks"]],
                             [("failed", 12), ("passed", 13)])
            self.assertGreater(report["gaps"], 0)

    def test_missing_export_and_incomplete_execution(self):
        with patch("ledger.subprocess.run", side_effect=FileNotFoundError("SECRET")):
            report = collect("opencode", "ses_root")
        self.assertNotIn("SECRET", str(report))
        self.assertTrue(report["lower_bound"])
        self.assertEqual(report["gaps"], 1)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "pi.events"
            path.write_text(json.dumps(dict(type="tool_execution_start", toolCallId=1,
                toolName="bash", args={"command": "/usr/bin/time -p uv run --frozen pytest"})))
            check = collect("pi", str(path))["sessions"][0]["checks"][0]
            self.assertEqual(check["result"], "unknown")
            self.assertIsNone(check["ms"])

    def pi(self, events):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "events"
            path.write_text("\n".join(map(json.dumps, events)))
            return collect("pi", str(path))

    def test_pi_only_successful_worker_reads_count(self):
        with tempfile.TemporaryDirectory() as directory:
            child = Path(directory) / "events.jsonl"
            parent = [
                dict(type="tool_execution_start", toolName="subagent", toolCallId=0,
                     args={"options": {"skill": "forge-author"}, "task": "verify SECRET"}),
                dict(type="tool_execution_end", toolName="subagent", toolCallId=0,
                     result={"details": {"asyncDir": directory}}),
            ]
            events = []
            for i, (worker, error, expected) in enumerate([
                ("SECRET", False, "unknown"), ("forge-author", True, "unknown"),
                ("forge-author", None, "unknown"), ("forge-author", False, "match"),
                ("eagle-reviewer", False, "mismatch"),
            ]):
                events.extend([
                    dict(type="tool_execution_start", toolName="read", toolCallId=i,
                         args={"path": f"/SECRET/skills/{worker}/SKILL.md"}),
                    dict(type="tool_execution_end", toolName="read", toolCallId=i, isError=error),
                ])
                child.write_text("\n".join(map(json.dumps, events)))
                report = self.pi(parent)
                self.assertNotIn("SECRET", str(report))
                session = report["sessions"][1]
                self.assertEqual(session["role"], "forge-author")
                self.assertEqual(session["skill_match"], expected)
            self.assertEqual(session["loaded_skills"], ["forge-author", "eagle-reviewer"])

    def test_wrong_public_skill_remains_visible_after_correction(self):
        with tempfile.TemporaryDirectory() as directory:
            parent = [
                dict(type="tool_execution_start", toolName="subagent", toolCallId=0,
                     args={"skill": "forge-author"}),
                dict(type="tool_execution_end", toolName="subagent", toolCallId=0,
                     result={"details": {"asyncDir": directory}}),
            ]
            events = []
            skills = ["implement", "forge-author"]
            for i, skill in enumerate(skills):
                events.extend([
                    dict(type="tool_execution_start", toolName="read", toolCallId=i,
                         args={"path": f"/skills/{skill}/SKILL.md"}),
                    dict(type="tool_execution_end", toolName="read", toolCallId=i, isError=False),
                ])
                (Path(directory) / "events.jsonl").write_text("\n".join(map(json.dumps, events)))
                with self.subTest(skill=skill):
                    session = self.pi(parent)["sessions"][1]
                    self.assertEqual(session["skill_match"], "mismatch")
                    self.assertEqual(session["loaded_skills"], skills[:i+1])

    def test_persisted_session_is_unsupported(self):
        report = self.pi([dict(type="session"), dict(type="message", message={"role": "user"})])
        self.assertGreater(report["gaps"], 0)
        self.assertTrue(report["unsupported_pi_session"])

    def test_cancelled_requests_and_management_calls(self):
        report = self.pi([
            dict(role="assistant", message={"role": "assistant", "content": [
                dict(type="toolCall", id="a", name="bash", arguments={"command": "pytest"}),
                dict(type="toolCall", id="b", name="subagent", arguments={})]}),
            *(dict(type="tool_execution_start", toolName="subagent", toolCallId=action,
                   args={"action": action}) for action in ("list", "status")),
        ])
        self.assertEqual(report["delegations"], 0)
        self.assertEqual(report["sessions"][0]["shells"], 0)
        self.assertEqual(report["gaps"], 2)

    def test_resume_forms_retain_children_after_bad_records(self):
        with tempfile.TemporaryDirectory() as directory:
            events = [None, dict(type="tool_execution_start"), dict(ts="bad")]
            for key in ("dir", "runId"):
                child = Path(directory) / key
                child.mkdir()
                (child / "events.jsonl").write_text(json.dumps(dict(type="tool_execution_start",
                    toolName="bash", toolCallId=1, args={"command": "pytest"})))
                events.extend([
                    dict(type="tool_execution_start", toolName="subagent", toolCallId=key,
                         args={"action": "resume", key: "missing"}),
                    dict(type="tool_execution_end", toolName="subagent", toolCallId=key,
                         result={"details": {"asyncDir": str(child)}}),
                ])
            report = self.pi(events)
            self.assertEqual(report["delegations"], 2)
            self.assertEqual([s["shells"] for s in report["sessions"]], [0, 1, 1])
            self.assertGreaterEqual(report["gaps"], 3)

    def test_foreground_transcript(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "transcript.jsonl"
            events = [
                dict(role="assistant", message={"role": "assistant", "content": [
                    dict(type="toolCall", id="t", name="bash", arguments={"command": "npm test"})]}),
                dict(sourceEventType="tool_execution_start", toolCallId="t", ts=1000),
                dict(sourceEventType="tool_execution_end", toolCallId="t", ts=1060, isError=False),
            ]
            path.write_text("\n".join(map(json.dumps, events)))
            root = path.parent / "pi.events"
            root.write_text("\n".join(map(json.dumps, [
                dict(type="tool_execution_start", toolName="subagent", toolCallId="call",
                     args={"task": "First read /SECRET/implement-address/SKILL.md. Then run: verify"}),
                dict(type="tool_execution_end", toolName="subagent", toolCallId="call",
                     result={"details": {"results": [{"transcriptPath": str(path)}]}}),
            ])))
            session = collect("pi", str(root))["sessions"][1]
            self.assertEqual(session["role"], "implement-address")
            self.assertEqual(session["checks"][0]["ms"], 60)

    def test_opencode_exports_each_session_once(self):
        def tool(name, i, data, meta):
            return dict(name=name, id=i, time=dict(ran=1000, completed=1025),
                        state=dict(status="completed", input=data, metadata=meta, content="SECRET"))

        def export(*tools):
            return json.dumps({"messages": [dict(type="assistant", model={"id": "actual"},
                                                content=list(tools))]})

        parent = export(*(tool("subagent", i, {"prompt": 'load "verify"'}, {"sessionID": "ses_kid"})
                          for i in range(2)))
        cancelled = dict(name="shell", id=3, state=dict(status="pending", input={"command": "pytest"}))
        child = export(cancelled, None, tool("skill", 4, {"id": "verify"}, {}),
                       tool("shell", 1, {"command": "git diff --check SECRET"}, {"exit": 1}),
                       tool("shell", 2, {"command": "cat tests/SECRET"}, {"exit": 0}))
        exports = iter([parent, child])

        def write_export(*args, stdout, **kwargs):
            stdout.write(next(exports).encode())

        with patch("ledger.subprocess.run", side_effect=write_export) as run:
            report = collect("opencode", "ses_root")
        self.assertEqual(run.call_count, 2)
        self.assertEqual(report["delegations"], 2)
        session = report["sessions"][1]
        self.assertEqual(session["role"], "verify")
        self.assertEqual(session["skill_match"], "match")
        self.assertEqual(len(session["checks"]), 1)
        self.assertEqual(session["checks"][0]["result"], "failed")
        self.assertEqual(session["checks"][0]["ms"], 25)
        self.assertNotIn("SECRET", str(report))

    def test_opencode_skill_receipts(self):
        for prompt, status, skill, expected in [
            ('Use the skill tool to load "atlas-docs", then run: verify', "completed", "scout-verifier", "mismatch"),
            ('load "forge-author"', "completed", "merge-pr", "mismatch"),
            ('load "implement"', "completed", "implement", "unknown"),
            ('load "atlas-docs"', "error", "atlas-docs", "unknown"),
            ('load "atlas-docs"', "running", "atlas-docs", "unknown"),
            ('load "atlas-docs"', "completed", "SECRET", "unknown"),
            ("Please verify this", "completed", "verify", "unknown"),
        ]:
            def export(command, stdout, **kwargs):
                state = (dict(status="completed", input={"prompt": prompt}, metadata={"sessionID": "ses_kid"})
                         if command[-1] == "ses_root" else dict(status=status, input={"id": skill}))
                tool = dict(name="subagent" if "metadata" in state else "skill", id=1,
                            time=dict(ran=10), state=state)
                stdout.write(json.dumps({"messages": [dict(type="assistant", content=[tool])]}).encode())

            with patch("ledger.subprocess.run", side_effect=export):
                report = collect("opencode", "ses_root")
            self.assertNotIn("SECRET", str(report))
            self.assertEqual(report["sessions"][1]["skill_match"], expected)


if __name__ == "__main__":
    unittest.main()
