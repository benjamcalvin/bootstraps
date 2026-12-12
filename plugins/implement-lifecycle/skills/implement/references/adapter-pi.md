# Pi adapter

Use the installed `pi-subagents` tool named `subagent`. For each new role launch a generic `delegate` child with `skill: <skill>` and `context: "fresh"` inside **options** on compact tool schemas. Example for the author:

```json
{
  "agent": "delegate",
  "model": "<provider/id>",
  "options": {"skill": "implement-code", "context": "fresh"},
  "task": "First read <absolute path to implement-code/SKILL.md>. Then run: <complete payload>"
}
```

Before each launch replace both occurrences of the role, the model, path and payload. Derive the absolute path from this installation's skills directory, a sibling of `implement`. Pi can expose just skill metadata. Naming a role in prose alone is insufficient. On older schemas listing skill and context at top level, move both there. If the role is unavailable, report the missing skill. Never search the host for it. Use the selected balanced or frontier model, respecting explicit user pins. No custom Pi agents.

Keep each run ID. Resume with `{"action":"resume","id":"<run ID>","message":"<follow-up payload>"}` when supported, including author corrections. Otherwise use a fresh delegate as above. For async work wait via `bg_wait` or the available wait tool. For supervision use a bounded timer if needed and inspect only session modification times.
