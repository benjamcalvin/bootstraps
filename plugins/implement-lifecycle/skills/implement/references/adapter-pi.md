# Pi adapter

Use the installed `pi-subagents` tool named `subagent`. For each new role launch a generic `delegate` child with `skill: <skill>` and `context: "fresh"` inside **options** on compact tool schemas. Example for the author:

```json
{
  "agent": "delegate",
  "async": true,
  "model": "<provider/id>",
  "options": {"skill": "forge-author", "context": "fresh"},
  "task": "First read <absolute path to forge-author/SKILL.md>. Then run: <complete payload>"
}
```

Before each launch replace both occurrences of the role, the model, path and payload. Resolve each worker directory as a sibling of `implement` in this installation's skills directory. Pi can expose just skill metadata. Naming a role in prose alone is insufficient. On older schemas listing skill and context at top level, move both there. If the role is unavailable, report the missing skill. Never search the host for it. Use the selected balanced or frontier model, respecting explicit user pins. No custom Pi agents.

Check the successful `read` receipt for the assigned worker path. The launch options alone prove only intent. On mismatch have the child read the right file and continue from existing evidence.

Use `async: true` for resumable children. Save the **async run ID** from the launch receipt and wait for completion with `bg_wait` or the available wait tool. Keep the parent alive through completion.

Resume a completed child with `{"action":"resume","id":"<async run ID>","message":"<follow-up payload>"}`. Wait on the new receipt and use its new ID for the next continuation. A foreground session UUID or transcript path is not an async run ID. If the harness only offers foreground execution or cannot resume the original run, skip async resume and delegate fresh with the prior outcome and current head. Never repeat a completed check just to restore context.
