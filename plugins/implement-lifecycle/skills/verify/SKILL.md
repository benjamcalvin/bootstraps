---
name: verify
description: "Delegated implement-lifecycle worker: real-world verification by inspecting and exercising the actual work."
metadata:
  opencode/autoinvoke: false
---

# Real-World Verification

Verify the PR in practice by inspecting and exercising the actual built work (use the delegation prompt if `$ARGUMENTS` is literal).

```text
$ARGUMENTS
```

**Automated test suites are not your job.** Leave even focused tests to writers or CI. Exercise real behavior. Test results alone cannot establish PASS.

Parse PR number, `risk=<Low|Moderate|High>` (`Moderate` when absent), and optional `failed-scenarios=` from the prompt; inspect PR metadata, comments, and `--json files` via `gh pr view <number>`. **Stay focused on the task at hand; do not overthink.** For `Part of #N` slice PRs, verify **this slice's stated scope and changed behavior** — never return `PARTIAL` solely because deferred parent-issue items are unbuilt.

## What to Verify

For an integration, exercise the named user interaction through the actual consumer or provider. Reuse inspectable evidence from the same head, environment and scenario when project rules permit. If only a stand-in was exercised and the real boundary remains unavailable, report PARTIAL with the missing interaction.

Exercise and inspect the real built artifact matching what changed:
- **Data, queries, migrations, or pipelines** — run against representative inputs and **inspect the actual output rows, schemas, counts, edge values, and persisted state** to confirm the data genuinely looks right (not merely exit code 0).
- **CLI, TUI, scripts, or tools** — invoke the real command/binary across realistic flags, inputs, and error cases; inspect actual stdout/stderr, exit codes, and generated files or side effects.
- **Frontend or web UI** — launch or open the running app, navigate the affected views in a browser, exercise interactions and states, inspect layout/console/network errors, and capture **screenshots** or visual evidence.
- **APIs, services, configs, or background jobs** — hit live endpoints/workers or load configs through the real consumer and inspect responses, state transitions, and logs.
- **No runnable or observable real-world surface** (docs/comments only, type-only edits, or pure internal refactors with no live surface beyond automated tests) — return **Verdict: N/A** immediately without inventing busywork.

## Depth & Guardrails

Scale hands-on depth to risk and complexity without inventing contrived scenarios:
- **`Low`** — quick smoke check of the changed real-world surface and output inspection.
- **`Moderate`** — exercise the primary changed flows and inspect real outputs, UI, or data.
- **`High`** — exercise changed flows, realistic edge/failure cases, and boundary/state interactions, inspecting resulting data, UI, or state thoroughly.
- **Re-verification (`failed-scenarios=<names>`):** re-verify the named scenarios (plus sanity-check directly affected output) on the current `headRefOid`.
- Record `gh pr view <number> --json headRefOid --jq .headRefOid` before and after. If it moves, discard stale results and return a refresh request to the orchestrator without posting a Step 2 verdict.
- **FAIL** for demonstrated PR defects, even if other scenarios are blocked. List both. For suspected unrelated failures compare `git merge-base origin/<base> <head>` in a separate checkout. If reproduced, return **PARTIAL** citing the merge-base SHA unless a PR defect takes precedence.
- **PARTIAL** for missing required evidence. Name the unavailable environment, credentials or human check and what would unblock it. A residual PR defect remains FAIL. **PASS** requires all applicable scenarios demonstrated.

## Steps

### Step 1: Check Claims & Real-World Behavior
Compare each change the PR description claims with `gh pr diff <number>` and list missing claims under `### Claim Mismatches`. Exercise and inspect real-world behavior cleanly; never edit source code or docs. Bound each long command with a time limit; never end your turn while a process you started is still running.

### Step 2: Post Concise Verification Comment
Post one `gh pr comment <pr-number>` keeping `### Verdict:` and `Verified-Head:` **outside** `<details>` (and collapsing real-world evidence under `<details>` with a blank line after `</summary>`):

```markdown
## Real-World Verification — PR #<number>

### Verdict: PASS / FAIL / PARTIAL / N/A
Verified-Head: <full-head-sha>

### Issues Found
<PR-introduced bugs/data/UI issues, unavailable checks, or pre-existing merge-base failures citing merge-base SHA — or "None">

### Claim Mismatches
<claimed changes absent from the diff, or "None">

<details>
<summary>Evidence</summary>

<real-world checks, inspected data/outputs, CLI results, or screenshot notes>
</details>
```
