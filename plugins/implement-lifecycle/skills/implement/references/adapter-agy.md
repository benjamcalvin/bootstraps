# Antigravity (agy) Adapter

Spawn a fresh isolated child via `invoke_subagent` with `TypeName: "self"`, instructing the child to `read_file` the mapped canonical `SKILL.md` first, followed by the complete payload. Map `balanced` to `Model: "flash"` and `frontier` to `Model: "inherit"`. Keep the returned `conversationId` for continuations. Use `swarm` (`action: "add"` with explicit `model`) only when the user explicitly pins a concrete model ID that `invoke_subagent` cannot express; otherwise prefer `invoke_subagent`.

For continuations (addressing feedback, follow-up delta reviews, clarifications, and re-verification), use `send_message` (`Recipient: "<conversationId>"`) rather than spawning a new child. Pass findings directly to the existing `forge-author` author child in its Continuation Mode without loading a second skill.

For supervision, use `schedule` (`DurationSeconds` set to the check-in interval) as the timer, `manage_subagents` (`Action: "list"`) for child status, and `manage_task` (`status`, `kill`) for a hung background task.

At the start of a run, compare the `version` in the installed `.antigravity-plugin/plugin.json` at the plugin root with `gh api repos/benjamcalvin/bootstraps/contents/plugins/implement-lifecycle/package.json --jq .content | base64 -d`. If the installed version is older, tell the user in one line to run `git pull` in their bootstraps checkout and then `agy plugin install ./plugins/implement-lifecycle` (`agy plugin uninstall implement-lifecycle` first if it reports the plugin already exists), and continue on the loaded version. Skip silently if `gh` cannot reach GitHub.
