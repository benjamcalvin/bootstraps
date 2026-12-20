# Claude Code Adapter

Spawn a fresh isolated subagent whose prompt begins `Use the implement-lifecycle:<skill> plugin skill`, followed by the complete payload. Pass the Agent tool's `model` parameter explicitly: `"sonnet"` for `balanced`; omit it (inherit) for `frontier`. **Never omit `model` on any `eagle-reviewer`, `atlas-docs`, `wrench-revisions`, or `scout-verifier` spawn**, because omitting `model` silently inherits `opus`. Keep the returned `agentId` for continuations. Sub-agents share the lead's Docket MCP connection and execution, so they cannot accept a child run: use the Docket delegation fallback.

For supervision, launch children in the background. Use a background Bash `sleep <interval>` as the check-in timer (its exit re-invokes you, as does a child's completion). Read a child's last activity from its output file's modification time (`stat`); never read that file in full.

Never pass `name` when spawning a sub-agent: reports from named sub-agents arrive as idle notifications that can be truncated or lost. Before ending a turn while any child is still running, start the check-in timer so a lost completion cannot stall the run past the lease. Once a child's role is done, stop any background work it left running with `TaskStop` so it does not keep the run alive.

For continuations (addressing feedback, follow-up delta reviews, clarifications, and re-verification), reuse that existing subagent via `resume: "<agentId>"` on the Agent tool (or `SendMessage` when available) rather than spawning a new subagent. Continue the existing `forge-author` author agent directly with its findings payload (using its Continuation Mode without loading a second skill).
