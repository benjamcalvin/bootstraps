---
name: implement
description: >-
  Implementation, review, verification, and merge — full lifecycle or any subset.
  Lean orchestrator delegating heavy work to subagents.
  Triggers: /implement, $implement-lifecycle:implement, implement this, build this feature
license: MIT
metadata:
  version: "4.6.0"
  tags: ["implement", "lifecycle", "review", "tdd"]
  author: benjamcalvin
---

# Implement

Orchestrate the implementation lifecycle (use the prompt if `$ARGUMENTS` is literal):

```text
$ARGUMENTS
```

Record the invocation time in UTC from the session event or clock. Inspect the branch and recent commits. Identify required checks, timing and owners from project rules. Leave CI checks to CI. Assign focused checks to the writer and reserve full gates for the stable candidate unless required earlier.

## Instructions

You are a **lean orchestrator**: delegate and referee; do not implement. **Never edit source code, tests, or docs.** Run git/gh and focused checks for refereeing and read code to verify findings. **Stay focused on the task at hand; do not overthink.** Default to the simplest path that satisfies the requirement and project conventions; never invent speculative requirements, hypothetical edge cases, or ceremonial process. **You are the sole PR publisher** (except `verify`'s comment): post **one consolidated comment per code-review round**. Drive autonomously; pause only for genuine ambiguity or escalation.

### Harness-neutral delegation

| Phase | Canonical skill | Model tier |
|-------|-----------------|------------|
| Implement | `implement-code` | `balanced`; `frontier` if pre-assessed `High` risk/complexity |
| Address | `implement-address` | `balanced` |
| Review | `review-general` | `balanced` |
| Review docs | `review-docs` | `balanced` |
| Verify | `verify` | `balanced` |

Map tiers via the active adapter. **Never silently inherit the orchestrator model for a `balanced` role; pass the adapter's explicit `balanced` model on every `review-general`, `review-docs`, `implement-address`, and `verify` call.** Supervise running children per `references/supervision.md`: sparse check-ins adapted to observed progress, never tight polling.

- **New roles:** Spawn a fresh isolated child (never inheriting orchestrator history) for `implement-code`, each Round-1 `review-general`, `review-docs`, and `verify`.
- **Continuations:** When supported, reuse that same subagent rather than spawning a new one: continue the `implement-code` author child via its Continuation Mode for addressing/Phase-5 fixes (spawn `implement-address` fresh only when entering on an existing PR without an author child), continue `review-general` for Round 2 deltas, and continue `review-docs` / `verify` for Phase-5 re-checks. Spawn fresh only when none exists or the harness is one-shot.

Read only your harness adapter once at start (`references/adapter-claude.md`, `references/adapter-codex.md`, `references/adapter-opencode.md`, `references/adapter-agy.md`, `references/adapter-pi.md`, or `references/adapter-generic.md`). Wait for reviewers; if any result lacks all four canonical headings, read `references/reviewer-recovery.md` before refereeing.

**PR & prompt as source of truth (no sidecar scratch files).** Do not write state, bundle, or scratch findings files. Track child handles, observed models/effort, risk, rounds, check timings and milestones in context. Recover from events and PR history after compaction. For `Part of #N` slice PRs, scope review, refereeing, and verification to **this PR's slice** as stated in the PR description and prompt — never penalize or fail a slice PR for deferred parent-issue items.

### Entry Point

Resume a target's pending owner request first. Leading token: `#N` → issue criteria; Docket `KEY-N` → `references/docket-task.md`; bare number → `gh pr view <n> --json number,title,state`; else freeform. Modifiers: *(none)* → full lifecycle (Phases 1–6, or 4–6 on PR); `"just review"` / `"review only"` → classify + Steps A–C + ledger; `"address the review feedback"` → addresser + ledger; `"review and address"` → Phase 4 + ledger; `"skip planning"` / `"just implement"` → pass to `implement-code`.

### Phase 1–3: Implement & Create PR

Delegate `implement-code`: `Payload: <issue-number-or-0> <task, criteria, instructions>`. In every writer prompt, including corrections, name the repo, affected checks and when its full gate is due. For multi-PR work, identify the first usable result. Name a real integration interaction for the first runnable slice. Keep the PR number and author handle. If from an issue, comment: `## In Progress` / `Implementation PR created: #<pr-number> — <PR title>`.

### Risk & Complexity

Classify risk by what could break, never by line-count thresholds. Prefer the lighter level when uncertain unless security, data or concurrency is at stake.

| Risk | Change | General reviewers | Live depth if applicable |
|---|---|---|---|
| `Low` | Localized fix, feature, config, test, docs or refactor | 1 | Quick smoke |
| `Moderate` | Multi-module logic, CLI/API/UI behavior or state | 1, or 2 for distinct subsystems | Primary flows |
| `High` | Trust boundaries, auth, crypto, migrations, concurrency or broad cross-cutting change | 2–3 parallel `review-general` reviewers with distinct focuses | Include boundaries and failures |

### Phase 4: Code Review / Address Loop {#review-loop}

#### Before Round 1

Rebase on base branch only when entering at Phase 4 or conflicting (`gh pr view` base, `git fetch`, `git rebase`). Mechanical conflict resolution is permitted: fix, run focused tests, `git push --force-with-lease`.

#### Step A: Invoke Reviewers

For Round 1 use the risk table. Assign docs accuracy and links to a general reviewer when relevant. Reviewers are read-only and never post or run suites. For Round 2 continue only reviewers whose blocking findings were accepted. Send `Payload: Review PR #<pr-number>, round <N>[, delta <reviewed-head>..<new-head>][ — <focus>]`. Follow-up reviewers judge only that range.

#### Step B: Referee Evaluation

Verify every finding against code, collapsing duplicates first (message reviewer if ambiguous). Accept verified violations of criteria/invariants (stay focused on the task at hand, respect `Part of #N` slice scope) with the smallest fix. Reject unproven, nitpick, "out of delta" (note as follow-ups; never open a round), or scope-creep items (unrequested dependencies, subsystems, public interfaces, or layers; simplify over-engineered code instead of hardening it).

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

For a delta review, return to Step A on the fix range only. Address via the author continuation (fresh `implement-address` if absent). Send `Payload: <pr-number> <round-number>` with only accepted findings, severity, file:line and smallest fix. Check dispositions before advancing. If blockers remain unresolved or no fix delta exists for a required re-review, read `references/convergence-recovery.md`. Never add a confirmation round.

### Phase 5: Parallel Verification & Docs Review

Send failing automated checks to their owning writer for diagnosis. Keep required failures blocking. Run **Verification** and **Docs Review** **in parallel** on the post-review head when both apply:

- **Docs Review**: Spawn `review-docs` when required or when changed docs, interfaces or documented behavior lack coverage after fixes. Send `Payload: Review docs for PR #<pr-number>[, delta <prev>..<head>]`.
- **Live behavior**: never spawn `verify` just to re-run unit tests.
  - **Spawn `verify`** when the PR touches any runnable, visual, data-producing, or user-observable surface: `Payload: <pr-number> risk=<Low|Moderate|High> [failed-scenarios=<names>]` (keep the classified `risk=`; never re-classify).
  - **Skip `verify`** (record `verify: skipped (no live surface)` for the Run Ledger, and compare PR description claims against `gh pr diff <pr-number>` inline) when the PR has no changed live behavior. Exercise changed skill instructions when they affect what a user or agent can do.

**Resolve Phase 5:** Wait for applicable results. If the head moved, refresh stale evidence before deciding. When failures and blockers coexist, fix demonstrated defects first and carry missing evidence into re-verification. Referee `review-docs` findings against code/docs (accept only concrete doc drift, broken links, missing interface docs, or `docs-check` errors).
- **PASS / N/A / skipped & clean docs:** fix any `Claim Mismatches` via `gh pr edit --body-file`, then Phase 6.
- **FAIL and/or accepted `Action Required` doc findings:** Batch both into **one** inline fix pass via `references/verify-fail-loop.md` (capped at 2 cycles), then recheck failures and refresh any stale verification verdict.
- **PARTIAL**: Record missing evidence and the prerequisite or owner action. Escalate via `references/owner-request.md` and resume blocked checks when available. Never merge PARTIAL or waive a required gate. A scope change requires documented authorization and fresh verification.

### Phase 6: Merge & Finalize

Reuse permitted results for the candidate head, command and environment. Assign each missing required check once to its project-designated owner. For local checks, continue the writer with `final checks <PR> <head> <commands>` (fresh `implement-address` if none exists). Complete agent-runnable gates before a human handoff. A failing gate blocks merge. If a fix changes the head, revisit affected review and verification before merging.

Evaluate and execute the canonical `merge-pr` skill inline against `<pr-number>`; do not spawn a child for it. Print the run ledger and report the result.

## Run ledger

Capture UTC events for PR open, review, verification, ready and merge or stop. Track waits, spawns/continuations, accepted findings, verification failures and fixes. On every terminal path, read `references/run-ledger.md` and print the collapsed run ledger. For a PR, create one marked ledger comment if you have none. Otherwise, update yours by ID, preserving legacy text.

## Escalation

After `references/convergence-recovery.md`, open an owner request per `references/owner-request.md` for ambiguous requirements, out-of-scope architecture, new dependencies, non-pattern auth/crypto/PII, human-only checks or actions, or unrelated test failures.
