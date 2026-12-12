---
name: implement
description: >-
  Implementation, review, verification, and merge — full lifecycle or any subset.
  Lean orchestrator delegating heavy work to subagents.
  Triggers: /implement, $implement-lifecycle:implement, implement this, build this feature
license: MIT
metadata:
  version: "4.8.0"
  tags: ["implement", "lifecycle", "review", "tdd"]
  author: benjamcalvin
---

# Implement

Orchestrate the implementation lifecycle (use the prompt if `$ARGUMENTS` is literal):

```text
$ARGUMENTS
```

Record UTC start, criteria, branch, required checks and risk. Leave exploration and reproduction to the author. Assign CI to CI, focused checks to writers and live scenarios to the verifier. Reserve full checks for the stable post-review commit unless required earlier. Never assign suites to reviewers or the verifier or repeat passing checks yourself.

## Instructions

Delegate and referee. **Never edit source code, tests, or docs.** Use git/gh and inspect code to verify findings. **Stay focused on the task at hand; do not overthink.** Follow project conventions, avoid speculative requirements, and pause only for ambiguity or escalation. Only you publish to the PR except the verifier's comment.

### Harness-neutral delegation

| Phase | Canonical skill | Model tier |
|-------|-----------------|------------|
| Implement | `forge-author` | `balanced`; `frontier` if pre-assessed `High` risk/complexity |
| Address | `wrench-revisions` | `balanced` |
| Review | `eagle-reviewer` | `balanced` |
| Review docs | `atlas-docs` | `balanced` |
| Verify | `scout-verifier` | `balanced` |

Use the assigned tier and pin the adapter’s model for balanced roles. Follow `references/supervision.md` for sparse checks, never tight polling.

- Spawn a fresh isolated child (never inheriting orchestrator history) for each new role or reviewer.
- For fixes, deltas and rechecks, reuse that same subagent rather than spawning a new one unless unavailable.

Read one adapter at start (`references/adapter-claude.md`, `references/adapter-codex.md`, `references/adapter-opencode.md`, `references/adapter-agy.md`, `references/adapter-pi.md`, or `references/adapter-generic.md`). Bind the exact ID where supported. Check the child's load receipt against it before accepting work. Missing receipt means unknown. On mismatch check for incidental reads or a prior correction first. Correct any outstanding wrong load in that child and reassess under the assigned skill without repeating completed work. If the child wrote code, use a fresh independent reviewer or verifier for that work.

Keep state in context, never scratch files. Recover child handles, model/effort, rounds, timings and risk from events and PR history. For `Part of #N`, review and verify only the slice described by the PR and prompt. Deferred parent items cannot fail it.

### Entry Point

Resume a target's pending owner request first. Leading token: `#N` → issue criteria; Docket `KEY-N` → `references/docket-task.md`; bare number → `gh pr view <n> --json number,title,state`; else freeform. Modifiers: *(none)* → full lifecycle (Phases 1–6, or 4–6 on PR); `"just review"` / `"review only"` → classify + Steps A–C + ledger; `"address the review feedback"` → addresser + ledger; `"review and address"` → Phase 4 + ledger; `"skip planning"` / `"just implement"` → pass to `forge-author`.

### Phase 1–3: Implement & Create PR

Delegate `forge-author`: `Payload: <issue-number-or-0> <task, criteria, instructions>`. Every writer prompt must name repo, focused commands and when the full gate is due. Say “defer full suite to final checks” unless required earlier. For multi-PR work, identify the first usable result. Name a real integration interaction for the first runnable slice. Keep the PR number and author handle. If from an issue, comment: `## In Progress` / `Implementation PR created: #<pr-number> — <PR title>`.

### Risk & Complexity

Classify risk by what could break, never by line-count thresholds. Prefer the lighter level when uncertain unless security, data or concurrency is at stake.

| Risk | Change | General reviewers | Live depth if applicable |
|---|---|---|---|
| `Low` | Localized fix, feature, config, test, docs or refactor | 1 | Quick smoke |
| `Moderate` | Multi-module logic, CLI/API/UI behavior or state | 1, or 2 for distinct subsystems | Primary flows |
| `High` | Trust boundaries, auth, crypto, migrations, concurrency or broad cross-cutting change | 2–3 parallel `eagle-reviewer` reviewers with distinct focuses | Include boundaries and failures |

### Phase 4: Code Review / Address Loop {#review-loop}

#### Before Round 1

Rebase on base branch only when entering at Phase 4 or conflicting (`gh pr view` base, `git fetch`, `git rebase`). Mechanical conflict resolution is permitted: fix, run focused tests, `git push --force-with-lease`.

#### Step A: Invoke Reviewers

For Round 1 use the risk table. Assign docs accuracy and links to a general reviewer when relevant. Include in reviewer prompts: “Read only. No tests or posts. Return ### Action Required, ### Recommended, ### Minor, ### Summary, each on its own line with findings or None. beneath it.” For Round 2 continue only reviewers whose blocking findings were accepted. Send `Payload: Review PR #<pr-number>, round <N>[, delta <reviewed-head>..<new-head>][ — <focus>]`. Follow-up reviewers judge only that range.

Check each result for all four headings before Step B. If even one is absent, read `references/reviewer-recovery.md` before refereeing. Apply this to docs reviewers too.

#### Step B: Referee Evaluation

Deduplicate. Before assigning severity, trace each example in code against the criteria (respect `Part of #N`). Clarify uncertainty with the reviewer. Accept verified criteria or invariant violations, including a regression for a supported caller or a reachable failure of the promised outcome, even in older code. Defer independent existing defects and "out of delta" observations without another round. Reject unsupported claims and nitpicks. Narrow an excessive remedy without dropping the defect. Choose the simplest remedy. Ask what would break if the extra code were removed. Keep protections against concrete failures. Avoid speculative layers, dependencies and interfaces.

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

For a delta review, return to Step A on the fix range only. Address via the author continuation (fresh `wrench-revisions` if absent). Send `Payload: <pr-number> <round-number>` with only accepted findings, severity, file:line and smallest fix. Check dispositions before advancing. If blockers remain unresolved or no fix delta exists for a required re-review, read `references/convergence-recovery.md`. Never add a confirmation round.

### Phase 5: Parallel Verification & Docs Review

Run **Verification** and **Docs Review** **in parallel** with outstanding writer final checks (Phase 6 dispatch below) on the stable post-review head when applicable and independent. Serialize shared builds, mutable fixtures, ports and other conflicts. Respect project ordering.

- **Docs Review**: Spawn `atlas-docs` when required or when changed docs, interfaces or documented behavior lack coverage after fixes. Send `Payload: Review docs for PR #<pr-number>[, delta <prev>..<head>]`.
- **Live behavior**: never spawn `scout-verifier` just to re-run unit tests. Pass only live scenarios and prior evidence.
  - **Spawn `scout-verifier`** when the PR touches any runnable, visual, data-producing, or user-observable surface: `Payload: <pr-number> risk=<Low|Moderate|High> [failed-scenarios=<names>]` (keep the classified `risk=`; never re-classify).
  - **Skip `scout-verifier`** (record `verify: skipped (no live surface)` for the Run Ledger, and compare PR description claims against `gh pr diff <pr-number>` inline) when the PR has no changed live behavior. Exercise changed skill instructions when they affect what a user or agent can do.

**Resolve Phase 5:** Wait for all applicable results before edits. Refresh stale evidence on head or input changes. Apply Step B to observed vs expected outcomes. A demonstrated requirement failure stays FAIL until fixed and rechecked. Send failing checks to their writer. Required failures block merge. Fix defects before resuming blocked checks. Accept only concrete doc drift, broken links, missing interface docs or `docs-check` errors from `atlas-docs`.
- **PASS / N/A / skipped & clean docs:** fix any `Claim Mismatches` via `gh pr edit --body-file`, then Phase 6.
- **FAIL and/or accepted `Action Required` doc findings:** Batch both into **one** inline fix pass via `references/verify-fail-loop.md` (capped at 2 cycles), then recheck failures and refresh any stale verification verdict.
- **PARTIAL**: Record missing evidence and the prerequisite or owner action. Escalate via `references/owner-request.md` and resume blocked checks when available. Never merge PARTIAL or waive a required gate. A scope change requires documented authorization and fresh verification.

### Phase 6: Merge & Finalize

Reuse permitted results for the candidate head, command and environment, including Phase 5 checks. Assign each missing required check once to its project-designated owner. For outstanding local checks, continue the writer with `final checks <PR> <head> <commands>` (fresh `wrench-revisions` if none exists). Complete agent-runnable gates before a human handoff. A failing gate blocks merge. If a fix changes the head, revisit affected review and verification before merging.

Evaluate and execute the canonical `merge-pr` skill inline against `<pr-number>`; do not spawn a child for it. Print the run ledger and report the result.

## Run ledger

Record UTC events for PR open, review, verification, ready and merge or stop. On Pi or OpenCode use the optional collector in `references/run-ledger.md` when events are available. Reconcile each check execution against tool events and worker reports, including pre-commit runs and retries. On every terminal path, read `references/run-ledger.md` and print the collapsed run ledger. For a PR, create one marked ledger comment if you have none. Otherwise, update yours by ID, preserving legacy text.

## Escalation

After `references/convergence-recovery.md`, open an owner request per `references/owner-request.md` for ambiguous requirements, out-of-scope architecture, new dependencies, non-pattern auth/crypto/PII, human-only checks or actions, or unrelated test failures.
