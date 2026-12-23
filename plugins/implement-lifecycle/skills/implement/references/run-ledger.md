# Run ledger

On every terminal path, show the outcome and any blocker, then the collapsed ledger. For a PR, look for your own ledger comment. If none exists, post one comment with the marked block below. On resume, read the latest version and update only that block by comment ID. Preserve other text, earlier attempts and holds. For an older unmarked ledger, add the marked block once and leave the original intact. Leave review and verification comments intact. Even after context compaction or across multi-PR sessions, every PR ledger must keep the `<!-- implement-lifecycle:ledger -->` / `<!-- /implement-lifecycle:ledger -->` markers, the `<details><summary>...</summary>` block (with a blank line after `</summary>`), and all canonical bullet labels below (including `Repository, harness and installed plugin version:` with observed orchestrator model and effort); the ledger never replaces or absorbs separate review (`references/consolidated-review.md`) or verification comments. If posting or updating is unsafe or unavailable, report that locally. Never edit someone else's comment.

## Optional event collector

From the project directory, set `skill` to this installed implement skill directory. Use Python 3 with one trusted local run. Pi needs the execution stream with `tool_execution_start` and `tool_execution_end`. For a new CLI run, capture stdout outside the repository with `events=$(mktemp)` in a private system temp directory and `pi --mode json -p "$prompt" > "$events"`. Pi follows child paths in that stream. A persisted Pi session file can trigger `unsupported_pi_session`. Use worker reports and PR history if the stream is missing. Never repeat a run to collect events.

OpenCode uses the installed CLI to export the root and linked sessions locally.

```sh
python3 "$skill/scripts/ledger.py" pi "$events"
python3 "$skill/scripts/ledger.py" opencode "$sessionID"
```

Use the JSON locally. Keep raw events outside the repository and PR. Count delegations separately from unique sessions. Each session shows its launch role, observed [model, effort or variant] pairs, UTC observation span and shell count. Spans can include idle time. Check candidates group identical commands by number. Each entry covers one shell call including any wrappers, pipelines or chained commands. Its result and milliseconds describe the whole call. Confirm actual checks and retries with writers, especially for compound commands or unrecognized tools. Missing timestamps or results stay unknown. Counts are lower bounds and gaps indicate unavailable or malformed evidence. If inputs or tools are absent, continue manually.

For child sessions, compare the requested `role` with `loaded_skills` (distinct known lifecycle IDs, including `implement` and `merge-pr`, from successful Pi reads or completed OpenCode skill calls). `skill_match` is `unknown` without evidence on both sides. Any different lifecycle skill yields `mismatch`, even after correction. Inspect the sequence locally for incidental reads and prior corrections before intervening. A match establishes only that the requested skill was observed, never that its instructions were followed. Record mismatches and corrections without paths, prompts or tool output.

## Reconciliation

Use harness events, check results and PR history. Record observed model IDs and effort per role where available. Label unknowns, distinguish skipped work and omit unreached milestones. Keep secrets out of commands. Use tool start and completion events for this run when available. Match by call ID across parent and children. Count one invocation once even if cited by several roles. Separate executions of the same command count separately, including before and after commit, retries and failures. Include actor, tested revision or working tree, result and measured duration. If child events are unavailable use the worker’s execution list. Mark incomplete counts as lower bounds. Never infer totals from the final green result.

Use a date-aware calculator on UTC timestamps, including dates across midnight. Measure from the original invocation through the latest outcome, including waits. For an existing PR start at review entry. Ready means all agent-runnable gates passed and only merge, approval or queue remains. Outstanding human-only tests block readiness. Report elapsed intervals separately from check durations. Never add overlapping intervals or attribute unexplained gaps to a model.

<!-- implement-lifecycle:ledger -->
<details>
<summary>Run ledger · <outcome> · <risk></summary>

## Run Ledger
- Repository, harness and installed plugin version: <repo> · <harness> · <version> · <orchestrator model and effort>
- Risk & complexity: <level and reason>
- Children: <requested role, observed loads or unknown, model, effort, spawns + continuations or skip reason, Docket child run or lead-tracked reason>
- Rounds: review <n>, Phase 5 <n>
- Accepted by round: <Action Required / Recommended / Minor counts after deduplication>
- Verification: <verdict, failures or missing evidence, correction cycles>
- Checks: <command or CI job, revision, environment, count, results and durations>
- Fix commits: <count>
- Milestones (UTC): <invoked, PR open or review entry, review complete, verify/docs complete, ready, merged or stopped>
- Wall-clock: <invocation to outcome, open or review entry to ready>
- External waits: <reason and interval or none observed>
- Stalls: <time, child, intervention and outcome or none>
- Follow-up items: <deferred findings or none>
- Outcome: <result, phase and owner request if any>

</details>
<!-- /implement-lifecycle:ledger -->
