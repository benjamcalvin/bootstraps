---
name: implement
description: >-
  Implementation, review, verification, and merge — full lifecycle or any subset.
  Lean orchestrator delegating heavy work to subagents.
  Triggers: /implement, $implement-lifecycle:implement, implement this, build this feature
license: MIT
metadata:
  version: "4.13.3"
  tags: ["implement", "lifecycle", "review", "tdd"]
  author: benjamcalvin
---

# Implement

Orchestrate the implementation lifecycle (use the prompt if `$ARGUMENTS` is literal):

```text
$ARGUMENTS
```

Record UTC start, criteria, branch, required checks and risk. Author explores and reproduces. Assign CI to CI, focused checks to writers, live scenarios to verifier; reserve full suites for the stable post-review commit unless required earlier. Never assign suites to reviewers/verifier or repeat passing checks.

## Instructions

Delegate and referee; **never edit source code, tests, or docs.** Use git/gh and inspect code to verify findings. **Stay focused on the task at hand; do not overthink.** Follow project rules, avoid speculative requirements, and pause only for ambiguity/escalation. Only you publish to the PR except the verifier.

### Harness-neutral delegation

| Phase | Canonical skill | Model tier |
|-------|-----------------|------------|
| Implement | `forge-author` | `balanced`; `frontier` if pre-assessed `High` risk/complexity |
| Address | `wrench-revisions` | `balanced` |
| Review | `eagle-reviewer` | `balanced` |
| Review docs | `atlas-docs` | `balanced` |
| Verify | `scout-verifier` | `balanced` |

Pin balanced models for balanced roles. Use `references/supervision.md` for sparse checks, never tight polling.

- Spawn a fresh isolated child (never inheriting orchestrator history) for each new task, PR, role, or reviewer; never reuse a worker across separate tasks or PRs.
- For fixes, deltas and rechecks on the **same task/PR**, reuse that same subagent rather than spawning a new one unless unavailable.

Read one adapter (`references/adapter-claude.md`, `references/adapter-codex.md`, `references/adapter-opencode.md`, `references/adapter-agy.md`, `references/adapter-pi.md`, or `references/adapter-generic.md`). Bind exact IDs where supported. Verify each child’s load receipt before acceptance (missing = unknown), excluding incidental reads and corrected mismatches; correct wrong loads in place without repeating work. Use a fresh independent reviewer/verifier for child-written code.

Keep state in context, never scratch files; recover handles, model/effort, rounds, timings and risk from events and PR history. After compaction or before a new PR in a long session, re-read `references/docket-task.md` (when targeting Docket), and `references/run-ledger.md` before posting ledgers. For `Part of #N`, review/verify only the PR/prompt slice; deferred items cannot fail it.

### Writer handoff

Append to every writer prompt, including corrections and final checks. Use the latest attempt.

```text
<repo, focused commands, required gates and timing> Defer suites to final checks unless required earlier.
Receipt: <command, result, tested tree, inputs, environment or none>
Decision: <cite pass or run when due, and why>. Compare tree and inputs before and after commit or amend. Cite a focused check without repeating it only if the latest applicable attempt passed, no failure of that check remains unresolved, command, inputs and environment match, and no fresh gate is due. Rerun on changed or uncertain inputs or when required.
```

### Entry Point

Resume pending owner requests first. Target: `#N` → issue criteria; Docket `KEY-N` → `references/docket-task.md` (Delegation before dispatch); bare number → `gh pr view <n> --json number,title,state`; else freeform. Modifiers: *(none)* → full lifecycle (Phases 1–6, or 4–6 on PR); `"just review"` / `"review only"` → classify + Steps A–C + ledger; `"address the review feedback"` → addresser + ledger; `"review and address"` → Phase 4 + ledger; `"skip planning"` / `"just implement"` → pass to `forge-author`.

### Phase 1–3: Implement & Create PR

Delegate `forge-author`: `Payload: <issue-number-or-0> <task, criteria, instructions>`. For multi-PR work, identify the first usable result. Name a real integration interaction for the first runnable slice. Keep the PR number and author handle. If from an issue, comment: `## In Progress` / `Implementation PR created: #<pr-number> — <PR title>`.

### Risk & Complexity

Rate potential breakage, never by line-count thresholds. When uncertain, default lower unless security, data or concurrency is at stake.

| Risk | Change | General reviewers | Live depth if applicable |
|---|---|---|---|
| `Low` | Localized fix, feature, config, test, docs or refactor | 1 | Quick smoke |
| `Moderate` | Multi-module logic, CLI/API/UI behavior or state | 1, or 2 for distinct subsystems | Primary flows |
| `High` | Trust boundaries, auth, crypto, migrations, concurrency or broad cross-cutting change | 2–3 parallel `eagle-reviewer` reviewers with distinct focuses | Include boundaries and failures |

### Phase 4: Code Review / Address Loop {#review-loop}

#### Before Round 1

Rebase on base only when entering at Phase 4 or conflicting (`gh pr view` base, `git fetch`, `git rebase`); resolve mechanical conflicts, run focused tests, `git push --force-with-lease`.

#### Step A: Invoke Reviewers

Use the risk table. Assign relevant docs and links. Tell reviewers: “Read only. No tests or posts. Return ### Action Required, ### Recommended, ### Minor, ### Summary, each on its own line with findings or None. beneath it.” Round 2 continues only reviewers with accepted blockers. Send `Payload: Review PR #<pr-number>, round <N>[, delta <reviewed-head>..<new-head>][ — <focus>]`. Follow-up reviewers judge only that range.

Check each result for all four headings before Step B. If even one is absent, read `references/reviewer-recovery.md` before refereeing. Apply this to docs reviewers too.

#### Step B: Referee Evaluation

Deduplicate. Record file:line, entry point/input, expected → observed or predicted → decision and smallest remedy. Label predictions. Trace each caller and saved-data contract against scope/code before severity. Clarify doubts with reviewers. Accept verified requirement/invariant violations, supported caller regressions and promised outcomes broken in older code. Narrow excessive fixes (ask what breaks on removal), keep concrete safeguards, cut extras. Defer unrequested features, independent old defects and "out of delta" notes without another round. Reject unsupported claims and nitpicks.

#### Step C: Post Consolidated Review

Post **one** comment via `references/consolidated-review.md`.

#### Step D: Decide after posting each review

Stop here for review-only requests. Route by the highest accepted severity after deduplication. Exit means Phase 5 or stop for review-and-address requests.

| Round and risk | None | Minor or Recommended | Action Required |
|---|---|---|---|
| Round 1 Low | Exit | Address and exit | Address and exit |
| Round 1 Moderate | Exit | Address and exit | Address and review delta |
| Round 1 High | Exit | Address and exit | Address and review delta |
| Round 2 any risk | Exit | Address and exit | Address and exit |

Review deltas via Step A on fixes only. Address via the author continuation (fresh `wrench-revisions` if absent). Send `Payload: <pr-number> <round-number>` with accepted examples only, severity, file:line, smallest fix and writer handoff. Check dispositions before advancing. If blockers remain unresolved or no fix delta exists for a required re-review, read `references/convergence-recovery.md`. Never add a confirmation round.

### Phase 5: Parallel Verification & Docs Review

Run **Verification** and **Docs Review** **in parallel** with outstanding writer final checks (Phase 6) on the stable head when applicable and independent. Serialize shared builds, mutable fixtures, ports and other conflicts. Respect project ordering.

- **Docs Review**: Spawn `atlas-docs` when required or when changed docs, interfaces or documented behavior lack coverage after fixes. Send `Payload: Review docs for PR #<pr-number>[, delta <prev>..<head>]`.
- **Live behavior**: never spawn `scout-verifier` just to re-run unit tests. Send live scenarios, compatibility risks by caller and prior evidence to the independent verifier.
  - **Spawn `scout-verifier`** when the PR touches any runnable, visual, data-producing, or user-observable surface: `Payload: <pr-number> risk=<Low|Moderate|High> [failed-scenarios=<names>]` (keep the classified `risk=`; never re-classify).
  - **Skip `scout-verifier`** (record `verify: skipped (no live surface)` for the Run Ledger, and compare PR description claims against `gh pr diff <pr-number>` inline) when the PR has no changed live behavior. Exercise changed skill instructions when they affect what a user or agent can do.

**Resolve Phase 5:** Wait for applicable results before edits; refresh stale evidence on head/input changes. Apply Step B to verifier effects per entry point; demonstrated requirement failures stay FAIL until fixed and rechecked. Route failing checks to their writer; fix defects before resuming blocked checks. Required failures block merge. Accept only concrete doc drift, broken links, missing interface docs or `docs-check` errors from `atlas-docs`.
- **PASS / N/A / skipped & clean docs:** fix any `Claim Mismatches` via `gh pr edit --body-file`, then Phase 6.
- **FAIL and/or accepted `Action Required` doc findings:** Batch both into **one** inline fix pass via `references/verify-fail-loop.md` (capped at 2 cycles), then recheck failures and refresh any stale verification verdict.
- **PARTIAL**: Record missing evidence and the prerequisite or owner action. Escalate via `references/owner-request.md` and resume blocked checks when available. Never merge PARTIAL or waive a required gate. A scope change requires documented authorization and fresh verification.

### Phase 6: Merge & Finalize

Reuse valid candidate-head results (including Phase 5) where command/environment match. Assign each missing required check once to its owner; for local ones, continue the writer with `final checks <PR> <head> <commands>` (fresh `wrench-revisions` if absent). Complete agent gates before human handoff; failing gates block merge. Head-changing fixes require revisiting affected review/verification.

Evaluate and execute the canonical `merge-pr` skill inline against `<pr-number>`; do not spawn a child for it. Print the run ledger and report the result.

## Run ledger

Record UTC events for PR open, review, verification, ready and merge or stop. On Pi or OpenCode use `references/run-ledger.md`'s collector when events exist. Reconcile checks against tool events and worker reports, including pre-commit runs and retries. On every terminal path, re-read `references/run-ledger.md` and print the collapsed run ledger (preserving markers, `<details>`, and all fields). Create one marked PR ledger comment or update yours by ID, keeping legacy text.

## Escalation

After `references/convergence-recovery.md`, open an owner request per `references/owner-request.md` for ambiguous requirements, out-of-scope architecture, new dependencies, non-pattern auth/crypto/PII, human-only checks or actions, or unrelated test failures.
