# Run ledger

On every terminal path, show the outcome and any blocker, then the collapsed ledger. When posting to a PR, keep one summary per PR. On resume, read the latest version of your own ledger comment and update just its marked block by comment ID. Preserve other text, earlier attempts and holds. For an older unmarked ledger, add the marked block once and leave the original intact. Leave review and verification comments intact. If an update is unsafe or unavailable, report that locally. Never edit someone else's comment.

Use harness events, check results and PR history. Record observed model IDs and effort per role where available. Label unknowns, distinguish skipped work and omit unreached milestones. Keep secrets out of commands. Count an execution once even if several roles cite it. Group repeated checks and retain failed attempts.

Use a date-aware calculator on UTC timestamps, including dates across midnight. Measure from the original invocation through the latest outcome, including waits. For an existing PR start at review entry. Ready means all agent-runnable gates passed and only merge, approval or queue remains. Outstanding human-only tests block readiness. Report elapsed intervals separately from check durations. Never add overlapping intervals or attribute unexplained gaps to a model.

<!-- implement-lifecycle:ledger -->
<details>
<summary>Run ledger · <outcome> · <risk></summary>

## Run Ledger
- Repository, harness and installed plugin version: <repo> · <harness> · <version> · <orchestrator model and effort>
- Risk & complexity: <level and reason>
- Children: <role, model, effort, spawns + continuations or skip reason>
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
