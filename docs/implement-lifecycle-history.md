# Implement Lifecycle in 2026

**Through 4.13.3 · 23 December 2026**

Three questions shaped this year’s changes. Who is responsible for a check? What evidence shows the change works? When is another round of review worth doing?

The history below groups related versions by the problem they addressed. Links point to the changes that introduced each behavior. The [marketplace changelog](../CHANGELOG.md) has the detailed entries.

## December · Make a run auditable

**4.13.3 · Prevent post-compaction drift and cross-task author reuse.** An audit of long multi-PR runs showed leads dropping ledger markers, `<details>`, canonical fields, and separate review comments after context compaction, and reusing a single `forge-author` child across separate tasks and PRs. `implement` now restricts continuations to the same task or PR, tells leads to re-read the Docket and ledger references after compaction or before a new PR, and pins the required ledger structure and separation from review and verification comments in `run-ledger.md`.

**4.13.2 · Align Codex, Claude, and Docket call shapes.** A cross-harness audit showed Codex registering child runs for read-only reviewers and verifiers, Claude leads omitting `model: "sonnet"` on low- and moderate-risk author spawns and skipping background launch or skill-load receipt checks, and leads across harnesses passing `claim_execution_id` as `execution`. The Codex adapter now mirrors the Claude and Antigravity Docket delegation split, the Claude adapter tightens model, background, and skill-load rules, and the Docket reference spells out UUID `execution` handles and `manage_plan` `accept`/`todos` shapes.

**4.13.1 · Antigravity delegates own their runs.** Antigravity children also share the lead's Docket execution, and an author child was refused its run. The Antigravity adapter now forwards the worker handle the same way the Claude adapter does.

**4.13.0 · Delegates own their runs.** Claude Code sub-agents share the lead's Docket connection, so they could not accept a child run and the lead tracked all their steps. Docket now issues a worker handle when a child run is registered, and the Claude adapter forwards it to delegates that own work. Delegates that own nothing stay lead-tracked.

**4.12.3 · Track OpenCode work.** An audit found OpenCode reading Docket but rarely claiming. OpenCode reaches MCP tools through Code Mode, where `claim_task` with a `key` argument silently claims the next ready task, and its install was a week-old snapshot. The OpenCode adapter now gives the Code Mode call shape and requires `item`. The README corrects 4.12.2's refresh advice, since `opencode plugin update` and `check` do not cover Git plugins.

**4.12.2 · Announce stale installs.** An audit found Antigravity running 4.9.0 for a week and OpenCode on a cached copy, because both install a snapshot that nothing refreshes, so the model followed outdated tool names. The Antigravity and OpenCode adapters now compare the loaded version with `main` at the start of a run and tell the user how to refresh, and the README documents the refresh for each.

**4.12.1 · Keep Claude Code runs inside the lease.** Claude Code leads no longer name sub-agents, because named sub-agents return their reports as idle notifications that can be truncated or lost. They start the check-in timer before ending a turn with a child running and stop finished children's background work, so a lost completion cannot stall a run past its claim lease.

**4.12.0 · Track every delegate.** An audit of a week of runs found reversed checklists, orphaned runs, stray lease lengths and argument errors. The [Docket reference](../plugins/implement-lifecycle/skills/implement/references/docket-task.md) now gives literal call shapes and syncs the full checklist in order. It also gives every delegate a child run or a lead-tracked step, and posts one progress comment per phase. Leftover runs from an earlier execution are reported to the owner, since only their original execution can close them.

**4.11.0 · Delegate one Docket step.** Bootstraps controls the [handoff](../plugins/implement-lifecycle/skills/implement/references/docket-task.md#delegation) in the `implement` skill before Claude Code’s `Agent`, Codex’s `spawn_agent`, Antigravity’s `invoke_subagent` or `swarm`, OpenCode’s `subagent` and Pi’s `pi-subagents` launch. The host supplies isolation and Docket access. Outside the skill, forward the assignment and worker brief manually.

**4.10.0 · Resume Docket work.** The lead matches the saved checklist to the assignment before continuing. Temporary milestones can stay local while claims, questions and delivery remain on the [Docket task](../plugins/implement-lifecycle/skills/implement/references/docket-task.md).

**4.9.0 · Show the example before deciding.** A command line can reject a spelling that a library still promises to accept. When compatibility is at risk, the independent verifier tries both paths and reports the result against each path’s contract. Reviewers distinguish predictions from observations. The referee keeps a demonstrated failure open until a fix passes verification.

Each writer handoff now pairs the latest focused check with a decision about reuse. A commit or message-only amend can keep the earlier pass. Changed or uncertain inputs and required checks on the final commit still call for a fresh run. [Workflow](../plugins/implement-lifecycle/skills/implement/SKILL.md)

**4.8.0 · Distinct worker identities.** A delegated author could be asked for `implement-code` and load `implement`, the orchestrator. The five workers now have distinct names. The optional collector compares requested and observed skill loads, preserves evidence of a corrected misroute and marks missing evidence unknown. Reviewers give concrete examples, and the referee distinguishes a broken promise from a separate existing defect. [#149](https://github.com/benjamcalvin/bootstraps/pull/149)

**4.7.0 · Account for work once.** Authors own reproduction and can reuse focused checks when the inputs remain valid. Independent final checks can overlap live verification on a stable revision. A local collector reads Pi and OpenCode events so the ledger can account for attempts omitted from a written summary. Shell status alone cannot establish that every test in a pipeline passed. [#148](https://github.com/benjamcalvin/bootstraps/pull/148)

**4.6.0–4.6.2 · Separate decisions, checks and waiting.** Centralized review decisions, shortened clean reviews and kept one ledger through resumptions. Writers and CI own automated suites. Verification distinguishes an observed defect from missing evidence. The adapters distinguish a launch receipt from completed work and resume Pi children with async run IDs. [#145](https://github.com/benjamcalvin/bootstraps/pull/145) · [#146](https://github.com/benjamcalvin/bootstraps/pull/146) · [#147](https://github.com/benjamcalvin/bootstraps/pull/147)

**4.5.0–4.5.1 · Accept Docket tasks.** A Docket task can start a run alongside existing issue and freeform workflows. Follow-up fixes preserved status on partial workflows and handled lease renewal and release. [#143](https://github.com/benjamcalvin/bootstraps/pull/143) · [#144](https://github.com/benjamcalvin/bootstraps/pull/144)

## November · Match the workflow to the risk

**4.1.0–4.4.0.** Added native OpenCode v2 support, scoped automated checks, separated time to ready from time spent awaiting merge, and introduced adaptive supervision. A PR closes an issue only when its own change completes the work, including required live steps. [#138](https://github.com/benjamcalvin/bootstraps/pull/138) · [#139](https://github.com/benjamcalvin/bootstraps/pull/139) · [#140](https://github.com/benjamcalvin/bootstraps/pull/140) · [#142](https://github.com/benjamcalvin/bootstraps/pull/142)

**4.0.0 · Simplify the default path.** Risk determines review depth. One general reviewer is the starting point, with distinct additional perspectives for higher-risk work. The author can handle corrections in context. Live verification and documentation review can proceed together. The orchestrator handles merge inline, guarded by the reviewed commit. This release retired specialist reviewer skills and intermediate workflow files. [#137](https://github.com/benjamcalvin/bootstraps/pull/137)

**3.11–3.24.** Introduced role-specific model tiers, review of just the changed lines after corrections, scoped verification and the first per-run ledger. Moved uncommon instructions into references, added Antigravity support and reused worker sessions for continuations. [#117](https://github.com/benjamcalvin/bootstraps/pull/117) · [#120](https://github.com/benjamcalvin/bootstraps/pull/120) · [#123](https://github.com/benjamcalvin/bootstraps/pull/123) · [#134](https://github.com/benjamcalvin/bootstraps/pull/134) · [#136](https://github.com/benjamcalvin/bootstraps/pull/136)

## July–August · Make reviews portable and finite

**3.2–3.10.** Delegation became explicit, review loops gained stopping rules and the referee consolidated reviewer output into one comment per round. Shared skills replaced harness-specific agent templates. A general reviewer and fewer repository assumptions made the same process usable in more projects. [#76](https://github.com/benjamcalvin/bootstraps/pull/76) · [#86](https://github.com/benjamcalvin/bootstraps/pull/86) · [#94](https://github.com/benjamcalvin/bootstraps/pull/94) · [#105](https://github.com/benjamcalvin/bootstraps/pull/105) · [#109](https://github.com/benjamcalvin/bootstraps/pull/109) · [#114](https://github.com/benjamcalvin/bootstraps/pull/114)

## March–April · Establish the pull request workflow

**2.0–3.1.** The first plugin in this repository coordinated planning, implementation, adversarial review, corrections and merge. Documentation review became a separate responsibility. Planning moved into the author’s work and issue management became its own plugin. [#26](https://github.com/benjamcalvin/bootstraps/pull/26) · [#40](https://github.com/benjamcalvin/bootstraps/pull/40) · [#41](https://github.com/benjamcalvin/bootstraps/pull/41) · [issue management split](https://github.com/benjamcalvin/bootstraps/commit/b96d44f)

## Upgrading from before 4.8

The public commands remain `implement` and `merge-pr`. Update custom prompts or integrations that pin internal worker IDs.

| Responsibility | Previous ID | Current ID |
|---|---|---|
| Implementation | `implement-code` | `forge-author` |
| Corrections | `implement-address` | `wrench-revisions` |
| Code review | `review-general` | `eagle-reviewer` |
| Documentation review | `review-docs` | `atlas-docs` |
| Live verification | `verify` | `scout-verifier` |

Dates follow the plugin manifest’s Git history. The marketplace changelog dates 2.1.0 to February 26, before this repository’s first lifecycle commit on March 8. The earliest version visible here is 2.0.0. This summary makes no claim about earlier releases or publication dates.
