# Docket tasks

Read this when the target is a Docket task key, `<KEY>-<n>` (for example `DKT-12`), instead of a GitHub issue. The task plays the issue's role for the whole run. Its body is the spec and acceptance criteria, its comments are the discussion, and its links are the dependencies.

Use the Docket MCP tools (`get_context`, `get_item`, `claim_task`, `comment_on_item`, `manage_plan`, `create_tasks`, `edit_body`, `release_task`). Pass a single task key in `item`. If the tools are disconnected, reconnect once, then stop and report `Docket tools unavailable — cannot read <KEY>`. Never guess a task's content. Never reach Docket through a hand-built HTTP client or bridge.

## Call shapes

Copy these shapes with real IDs. Each write that takes a `request_id` gets a fresh one. `comment_on_item` takes `body`, never `comment`. The lease is always 240 minutes. Leads omit `execution` on their own MCP connection and never pass `get_item`'s 64-hex SHA-256 `claim_execution_id` fingerprint as `execution` — `execution` is strictly a server-issued UUID handle from `claim_task` (`new_execution`) or a worker brief. On worker runs, `manage_plan` `accept` and `finish` always require `item`, and `manage_plan` `todos` takes `steps` of `{title, status}` (never `id`, unlike `sync`).

```text
claim_task      {"item":"DKT-12","lease_minutes":240,"plan":["Implement and open the PR","Review and address findings","Verify the candidate","Merge the verified PR"]}
comment_on_item {"item":"DKT-12","kind":"progress","body":"Round 1: 2 Action Required accepted","extend_lease_minutes":240}
manage_plan     {"item":"DKT-12","command":{"action":"start","role":"implement","request_id":"start-1","steps":[{"title":"Implement and open the PR"},{"title":"Review and address findings"}]}}
manage_plan     {"item":"DKT-12","command":{"action":"sync","run":"<run>","revision":3,"request_id":"sync-2","steps":[{"id":"<s1>","status":"done"},{"id":"<s2>","status":"in_progress"},{"id":"<s3>","status":"pending"},{"id":"<s4>","status":"pending"}]}}
manage_plan     {"item":"DKT-12","command":{"action":"accept","run":"<child>"},"execution":"<uuid>"}
manage_plan     {"item":"DKT-12","command":{"action":"todos","run":"<child>","steps":[{"title":"Implement and open the PR","status":"in_progress"}]},"execution":"<uuid>"}
release_task    {"item":"DKT-12","status":"review","result":"<one-line outcome>","details":"<evidence>","delegate_runs":["<child>"]}
```

## Entry

1. `get_context`, once, for your handle and the owner's handle. `get_item <KEY>`, and note its status: Finishing depends on the status the task had when the run entered, before any claim.
2. **Owner requests first.** If a `blocked_by` link names an `Owner request:` task, open or done, follow **Resuming** below before anything else.
3. **Blocked.** Any other open `blocked_by` task stops the run: report the blocker and stop without claiming.
4. **Status.**
   - `done` or `canceled`: report it and stop.
   - `review`: report it and stop, unless the prompt asks to review or address an existing PR.
   - `waiting`: reread the target comments even after handling a linked request. A `Blocked on <request key>` notice clears with that request. Check the latest clarification separately. A past request or its summary cannot answer it. Require a clear subsequent owner reply to the question and carry the answer forward. If any question remains unanswered or the reason for waiting is unclear, stop without claiming or repeating the question.
5. **Claim.** Check the holder first, including on resume. Stop on another holder, `held by another execution of this agent` or an uncertain handoff, even under a shared handle. Never force a takeover. On resume, first page `manage_plan` `list` with `mine:true`. Claim with the `claim_task` shape, passing `plan` titles for the phases in scope (no handback step) only when this execution has no active run on the task. If the tool rejects `plan` as an argument, claim without it. If a successful receipt shows no checklist (for example `Automatic planning needs a writable journal and an execution ID`), never repeat the claim: check `manage_plan` `list` with `mine:true`, then `start` once if writable. A run started with a modifier claims the same way.
6. **Leftover runs.** Page through `manage_plan` `list` for active runs by your actor from another execution, other than children of your own run. Only their original execution or the owner can close them, so never force a claim to retire one. Name each run ID in your handback `details` so the owner can close it.
7. Read the parent project's body when the task body leans on it (`Project: <KEY>`). Read each linked task the body names.

## Checklist and progress

The lead owns the task, its claim and the checklist. If `manage_plan` is advertised but missing, refresh or reconnect once. If absent, denied, read-only or offline, keep steps in context, continue permitted task work and report unsynced state at handoff. Plan writes never renew the lease, answer a question or change task status.

1. **Find the right run.** Keep the task key, run ID, latest revision and step IDs in session context. On reconnect or incomplete evidence, page `list` with `mine:true` and the same filters. Use `get` to check run ID, task, actor, execution, role and steps against this assignment. Resume only a confirmed active match in this execution (`you`), never the newest by default. On ambiguity, stay local.
2. **Phase points.** Before Phase 4, before each review round, before each addresser run, before Phase 5 and just before `merge-pr`:
   - Sync the full checklist with the `sync` shape. Send every step in its current order with its `id` and `status`, and append new steps by `title` at the end. The server moves received steps to the front, so a partial list scrambles the order. Keep a step with a live child outstanding.
   - Post one `progress` comment with the outcome, using the shape above. It renews the lease, so never re-claim separately. Before Phase 4 the comment is `Implementation PR created: <PR URL> — <PR title>`. Later examples: `Round 1: 2 Action Required accepted`, `Verification PASS on <head>`.
   - Put logs in `details` or `audience: "agent"`. Post outcomes, not narration, and no other progress comments. If a reply shows another holder or a lost claim, stop writes and report.
3. **Recover safely.** After a lost reply, retry the identical input from the same execution. On a revision conflict, `get`, reconcile and use a fresh request ID. After an interruption or owner wait, repeat Entry and reconcile with the task, PR and check evidence. Preserve the entry status, run ID, revision, step IDs, remaining work and each worker's host handle, child run ID and registration request ID in the session handoff.
4. **Finish your run** before releasing the task, including after an inline merge and before the delivery release. Leave a run active only for a planned resume. Sync the actual outcome. Page `get` with `outstanding:true`. Resolve remaining work or record lasting obligations on durable tasks, and pass `acknowledge_unfinished:true` after reviewing unfinished steps or any abandoned or unfinished child, which the server requires on the parent's close. Then `close` with the run ID, latest revision and status `closed` or `abandoned`. Apply the delegation checks below before any release.

## Delegation

Every delegate (`forge-author`, `wrench-revisions`, each `eagle-reviewer`, `atlas-docs`, `scout-verifier`) gets a step in your checklist. While you hold an active checklist, register a child run on that step before launch. Only a separate execution, or a child holding the worker handle, can accept it. A child run's brief may carry that handle, and a child on a shared connection passes it as `execution` on every Docket call. Never register a run the child cannot accept. When the adapter does not say, register the first child. If its `accept` is refused, abandon that pending run and use the fallback for the rest of the run.

**Fallback.** Use it with no separate child execution, no checklist, a child without Docket tools, a delegate that owns no Docket work or the 16-child limit. Sync the step `in_progress` at launch and `done` after you verify the result. Tell the child, outside the payload, to report back and leave Docket writes to the lead. Record `Docket: lead-tracked (<reason>)` for that child in the ledger. Quick lookups and read-only help need neither.

1. **Before launch**, add or select a pending step by ID. Save the exact assignment and a fresh request ID. For example:

   ```json
   {
     "item": "DKT-12",
     "command": {
       "action": "start",
       "parent_run": "<parent>",
       "parent_step_id": "<step>",
       "request_id": "author-1",
       "role": "forge-author",
       "steps": [{"title": "Implement and open the PR"}]
     }
   }
   ```

2. **Hand off once.** Save the child run ID before launch and the host handle on receipt. Outside the payload, forward the exact assignment and the returned worker brief verbatim. The worker reads `get_item({"item":"<KEY>","run":"<child>"})`, then writes only that run with `manage_plan` `accept` (always passing `item`), `todos` (`steps` of `{title, status}`, never `id`) and `finish` (always passing `item`), passing the brief's UUID `execution` handle (never `claim_execution_id`), plus plain `audience: "agent"` comments where the host permits them (a refused comment is expected, not a failure). It returns findings, blockers, the run ID and any refused `accept`. On a refused `accept` (`Only a separate execution of this agent can accept a pending assignment`) it stops Docket writes and continues its work. On return, check for a refusal and switch that step and later delegates to the fallback. It never claims, releases, posts `progress` or questions, edits the parent or passes on the assignment.
3. **Recover by ID.** Replay a lost registration reply with identical input and request ID. Check both host and journal before retrying dispatch. Resume the original worker and run, never launch twice on uncertainty. If launch fails or tools or the brief are missing, confirm the worker cannot still accept, then abandon the unaccepted child before falling back. For accepted work, resume that execution or seek owner reconciliation. If state is unknown, preserve the IDs and report the blocker.
4. **Verify from leaves up.** Refresh the parent revision after registration. Check the exact child is closed with zero outstanding steps and verify its findings before marking the parent step done. Reconcile abandoned work explicitly. Before every release, including inline merge and parking, check the whole delegated tree and pass completed child IDs for this task in `release_task.delegate_runs` (up to 16). Omit the field when empty. Stop on failed checks. Never retry by dropping IDs.

Children may lack the Docket tools, so always pass the task inline. The `forge-author` payload is `Payload: <KEY> <task title>`, followed by exactly two things: the task body verbatim, and any relevant owner answers to the task question or linked request. Omit the rest of the discussion.

The PR description links the task as it would an issue: `Closes <KEY>` only when this PR's diff completes the task, live steps included, and `Part of <KEY>` otherwise. GitHub does not act on either line; `merge-pr` does.

## Projects and chunk tasks

When the target is a project or a list of chunk tasks, treat each chunk as its own target. Claim it with its own checklist before delegating its work, link its PR with `Closes <chunk KEY>` and let `merge-pr` complete it when that PR merges. Never work a chunk unclaimed or close chunks together at the end.

## Outages and session end

- After reconnecting, reconcile each task you touched: claim it, sync its checklist, then continue or release. Stop on `held by another execution`. Never `complete_task` a task you do not hold.
- Before the session ends, release or hand off every claim you hold, as Finishing says.

## Owner requests

Keep decisions and blockers on the task. Before parking for clarification, apply the delegation checks above. A question can clear the lease. If any assignment is unresolved or uncertain, keep the claim renewed and report the blocker without posting the question or releasing. Once reconciled, ask via `comment_on_item` with `kind: "question"` and optional `choices`. Check the returned status (normally `waiting`). For an owner action or bundled decisions, use the linked request below.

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

- **Answered:** the request is done, or its comments carry the owner's reply. Read the answers from the request's comments, confirm the end state where you can, comment a short summary on the target, complete the request if it is still open, then return to Entry step 3 before resuming the parked phase.
- **Not answered:** report that it is still waiting and stop.
- **Already handled:** a done request whose summary is already on the target needs nothing more. Continue from Entry step 3.

## Revising the spec

When `convergence-recovery.md` revises or clarifies the issue, edit the task body with `edit_body`, passing the `version` you read. Then say what changed with `comment_on_item`.

## Finishing

After a merge, `merge-pr` releases the task with the only delivery update: see its issue-updates reference, under Docket tasks. Keep a claim after a merge only when this session will work the task again before it ends, such as the next chunk in this run. Release it before the session ends. Do not release twice. For other terminal paths, including a parked run, check the current holder and release your claim with a concise human-readable `result` and evidence in `details`. Two exceptions release nothing: a stop before Entry step 5, which never claimed, and a stop because another actor or execution holds the task. Otherwise apply the first matching rule:

1. **Pending task question:** preserve `waiting`. Release any remaining claim to `waiting` without repeating the question.
2. **A review-only or address-only run on a task that was in `review` at Entry step 1:** release with status `review` and include the outcome plus `Blocked on <request key>` if it opened an owner request.
3. **The run opened an `Owner request:` task, or is blocked on one:** release with status `waiting` and include `Blocked on <request key>`.
4. **Any other exit before a merge:** release with status `open` and a result giving the reason the run stopped.

When only live steps remain after a `Part of <KEY>` merge, open an owner request for them before invoking `merge-pr`, so its release takes rule 3.

Use the task key wherever the ledger would name an issue: `Outcome: awaiting owner — <request key>`.
