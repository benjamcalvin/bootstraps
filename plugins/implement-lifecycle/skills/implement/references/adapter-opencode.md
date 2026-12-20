# OpenCode v2 adapter

Use the `subagent` tool with a description and a prompt beginning `Use the skill tool to load "<skill>", then run:` followed by the complete payload. Choose `lifecycle-balanced` or `lifecycle-frontier` for the corresponding tier when available, otherwise `general`. Honor explicit model pins. Avoid `explore`, which denies skill access by default.

Have the child check the completed `skill` call's ID before running the payload. A prompt or launch receipt proves only intent. Correct a wrong load in the same session and reuse valid work.

For sequential work and noninteractive runs, use foreground calls. Omit `background` when foreground is the default. With `--standalone` the private server can exit with the CLI and abort background work. Only dispatch in the background if the session will stay alive to receive completion.

- A completed result is ready for evaluation. Keep its `sessionID` and consume it immediately.
- A launch receipt is pending, even when the tool call succeeded. Keep the session alive and wait for the matching completion message. Never treat a launch or process exit code as a verdict. Check for interruption or errors before advancing.
- For corrections, delta review and rechecks, pass the existing `sessionID` to `subagent`. If interrupted, resume unfinished work against the current head. Never start a duplicate while it is active.

**Docket.** On OpenCode 2.2.5 MCP servers are exposed through Code Mode, so call a Docket tool inside the `execute` tool as `return await tools.docket.<tool>({...})`, or find it with `tools.search({ query })`. Pass the task as `item`: `claim_task` ignores an unknown argument such as `key` and claims the next ready task instead (server fix tracked in Docket DKT-5975). On a Docket target, follow `docket-task.md`.

For supervision use the session's last-updated time at the check-in interval. Avoid tight polling.

At the start of a run, compare the loaded `implement` skill's own `SKILL.md` `metadata.version` with the `version` in main's `package.json` (`gh api "repos/benjamcalvin/bootstraps/contents/plugins/implement-lifecycle/package.json?ref=main" --jq .content | base64 -d`), numerically by major, minor, then patch (4.9.0 is older than 4.12.2). If the loaded version is older, tell the user in one line to follow the OpenCode refresh steps in the bootstraps README, and continue on the loaded version. Skip silently on any error (`gh` missing, unauthenticated or unreachable).
