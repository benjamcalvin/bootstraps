# Docket tasks

Read this when the target is a Docket task key, `<KEY>-<n>` (for example `DKT-12`), instead of a GitHub issue. The task plays the issue's role for the whole run. Its body is the spec and acceptance criteria, its comments are the discussion, and its links are the dependencies.

Use the Docket MCP tools (`get_context`, `get_task`, `claim_task`, `comment_on_task`, `create_tasks`, `update_tasks`, `release_task`). If they are not connected, stop and report `Docket tools unavailable — cannot read <KEY>`. Never guess a task's content.

## Entry

1. `get_context`, once, for your handle and the owner's handle. `get_task <KEY>`, and note its status: Finishing depends on the status the task had when the run entered, before any claim.
2. **Owner requests first.** If a `blocked_by` link names an `Owner request:` task, open or done, follow **Resuming** below before anything else.
3. **Blocked.** Any other open `blocked_by` task stops the run: report the blocker and stop without claiming.
4. **Status.**
   - `done` or `canceled`: report it and stop.
   - `review`: report it and stop, unless the prompt asks to review or address an existing PR.
   - `waiting` with no owner request: report the open question from its comments and stop.
5. **Claim.** `claim_task <KEY>` with `lease_minutes: 240`. Re-claim the same way before Phase 4, before each review round, before each addresser run, before Phase 5, and just before invoking `merge-pr`. A run started with a modifier re-claims at whichever of these points it reaches. A re-claim by the holder renews the lease. If any claim or re-claim shows another holder, report the holder and stop the run without releasing the task.
6. Read the parent project's body when the task body leans on it (`Project: <KEY>`). Read each linked task the body names.

## Delegation

Children may lack the Docket tools, so pass the task inline. The `implement-code` payload is `Payload: <KEY> <task title>`, followed by exactly two things: the task body verbatim, and the owner's answers copied from the owner-request task's comments, when a request was answered. The target's own comments are not passed.

The PR description links the task as it would an issue: `Closes <KEY>` only when this PR's diff completes the task, live steps included, and `Part of <KEY>` otherwise. GitHub does not act on either line; `merge-pr` does.

After the PR opens, post `comment_on_task <KEY>` (kind `progress`): `Implementation PR created: <PR URL> — <PR title>`.

## Owner requests

The format, the rules for what goes in a request and the waiting rules are in `owner-request.md`. For a Docket target, the request is a Docket task, not an issue:

- `create_tasks` with these fields:
  - title `Owner request: <what is needed> (<KEY>)`
  - `parent`: the target's parent project, when there is one
  - `assignee`: the owner's handle
  - `visibility: "standard"`
  - `priority: "high"`
  - a `blocks` link to `<KEY>`
  - the request template as its body, with `**Blocks:** <KEY>`
- No `needs-owner` label: the assignee and the `blocks` link carry that meaning.
- The `When done` line replaces the issue version. It asks the owner to comment the answers on the request, complete it, and rerun `/implement <KEY>`.
- Post `Blocked on <request key>` on the PR when one exists.
- Keep working on what doesn't depend on the answer, per "While waiting". When the run parks or ends, release `<KEY>` as Finishing says. On the target, `Blocked on <request key>` is posted only in the release comment, never as a separate comment.

**Resuming.** The target's `blocked_by` link names the request.

- **Answered:** the request is done, or its comments carry the owner's reply. Read the answers from the request's comments, confirm the end state where you can, comment a short summary on the target, complete the request if it is still open, claim the target as Entry step 5 says, and continue from the parked phase.
- **Not answered:** report that it is still waiting and stop.
- **Already handled:** a done request whose summary is already on the target needs nothing more. Continue from Entry step 3.

## Revising the spec

When `convergence-recovery.md` revises or clarifies the issue, edit the task body with `update_tasks`, passing the `version` you read. Then say what changed with `comment_on_task`.

## Finishing

After a merge, `merge-pr` posts the delivery or progress comment and sets the task's status: see its issue-updates reference, under Docket tasks. Every other terminal path releases the claim, so no lease outlives the run. Two exceptions release nothing: a stop before Entry step 5, which never claimed, and a stop because another actor holds the task. Apply the first rule that matches:

1. **A review-only or address-only run on a task that was in `review` at Entry step 1:** comment the outcome, plus `Blocked on <request key>` if it opened an owner request, then release with status `review`.
2. **The run opened an `Owner request:` task, or is blocked on one:** release with status `waiting` and comment `Blocked on <request key>`. This is the only case that releases `waiting`, so a `waiting` task always has a request to resume from.
3. **Any other exit:** release with status `open` and a comment giving the reason the run stopped.

When only live steps remain after a `Part of <KEY>` merge, open an owner request for them before invoking `merge-pr`, so its release takes rule 2.

Use the task key wherever the ledger would name an issue: `Outcome: awaiting owner — <request key>`.
