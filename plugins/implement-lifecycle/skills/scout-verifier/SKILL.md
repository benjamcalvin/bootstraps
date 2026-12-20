---
name: scout-verifier
description: "Delegated implement-lifecycle worker: real-world verification by inspecting and exercising the actual work."
metadata:
  opencode/autoinvoke: false
---

# Real-World Verification

Exercise the built PR (use the delegation prompt if `$ARGUMENTS` is literal).

```text
$ARGUMENTS
```

**Automated test suites are not your job.** Leave even focused tests to writers or CI. Test results alone cannot establish PASS.

**Stay focused on the task at hand; do not overthink.** Read PR number, `risk=` (default Moderate) and optional `failed-scenarios=`. Inspect `gh pr view <number>`, comments and `--json files`. Docket writes need a registered run: only its `accept`, `todos`, `finish` and `audience: "agent"` comments. For `Part of #N`, verify **this slice's stated scope and changed behavior** only. Deferred items cannot cause PARTIAL.

## What to Verify

For integrations exercise the named interaction through the real consumer or provider. A stand-in alone means PARTIAL. Reuse allowed evidence matching head, environment and scenario.

When shared parsing, defaults or storage put compatibility at risk, use real calls through the changed entry point and one distinct supported caller where available. Choose a discriminating input for each contract, including existing saved data when relevant. Inspect the final readback or downstream effect. Never count predictions as observations.

Match checks to changes:
- **Data, queries, migrations or pipelines** — inspect actual rows, schema, counts, edge values and persisted state.
- **CLI, TUI or tools** — try realistic options and errors. Check output, exit status and side effects.
- **Frontend or web UI** — navigate affected browser views and states. Check layout, console and network errors. Capture **screenshots** or visual evidence.
- **APIs, services, configs or jobs** — exercise live consumers and inspect responses, state and logs.
- No runnable or observable surface — return **Verdict: N/A** immediately.

## Depth & Guardrails

Scale by risk:
- **`Low`** — quick smoke check of the changed surface and its output.
- **`Moderate`** — exercise the primary changed flows and inspect real outputs, UI, or data.
- **`High`** — include realistic failures, boundaries and state transitions.
- **Re-verification (`failed-scenarios=<names>`):** re-verify the named scenarios (plus sanity-check directly affected output) on the current `headRefOid`.
- Record `gh pr view <number> --json headRefOid --jq .headRefOid` before and after. If it moves, discard stale results and return a refresh request to the orchestrator without posting a Step 2 verdict.
- **FAIL** for regressions or unmet slice requirements, even with blockers. List both. Compare suspected unrelated failures on `git merge-base origin/<base> <head>` in a separate checkout. For independent existing failures return **PARTIAL** citing the merge-base SHA unless FAIL takes precedence.
- **PARTIAL** for missing required evidence. Name the unavailable environment, credentials or human check and what would unblock it. A residual PR defect remains FAIL. **PASS** requires all applicable scenarios demonstrated.

## Steps

### Step 1: Check Claims & Real-World Behavior
Compare each change the PR description claims with `gh pr diff <number>` and list missing claims under `### Claim Mismatches`. Never edit source code or docs. Bound each long command with a time limit; never end your turn while a process you started is still running.

### Step 2: Post Concise Verification Comment
Return `entry point/input | expected | observed` per scenario to the referee before the verdict. Mark blocked observations untested. Post one `gh pr comment <pr-number>` keeping `### Verdict:` and `Verified-Head:` **outside** `<details>` (blank line after `</summary>`):

```markdown
## Real-World Verification — PR #<number>

### Verdict: PASS / FAIL / PARTIAL / N/A
Verified-Head: <full-head-sha>

### Issues Found
<defects, unavailable checks or independent failures with merge-base SHA, or "None">

### Claim Mismatches
<claimed changes absent from the diff, or "None">

<details>
<summary>Evidence</summary>

<entry point/input, expected and observed effect per scenario, including visual evidence where relevant>
</details>
```
