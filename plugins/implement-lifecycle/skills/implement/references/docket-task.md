# Docket tasks

Read this when the target is a Docket task key, `<KEY>-<n>` (for example `DKT-12`), instead of a GitHub issue. The task plays the issue's role for the whole run. Its body is the spec and acceptance criteria, its comments are the discussion, and its links are the dependencies.

Use the Docket MCP tools (`get_context`, `get_item`, `claim_task`, `comment_on_item`, `create_tasks`, `edit_body`, `release_task`). Pass a single task key in `item`. If the tools are disconnected, stop and report `Docket tools unavailable — cannot read <KEY>`. Never guess a task's content.

## Entry

1. `get_context`, once, for your handle and the owner's handle. `get_item <KEY>`, and note its status: Finishing depends on the status the task had when the run entered, before any claim.
2. **Owner requests first.** If a `blocked_by` link names an `Owner request:` task, open or done, follow **Resuming** below before anything else.
3. **Blocked.** Any other open `blocked_by` task stops the run: report the blocker and stop without claiming.
4. **Status.**
   - `done` or `canceled`: report it and stop.
   - `review`: report it and stop, unless the prompt asks to review or address an existing PR.
   - `waiting`: reread the target comments even after handling a linked request. A `Blocked on <request key>` notice clears with that request. Check the latest clarification separately. A past request or its summary cannot answer it. Require a clear subsequent owner reply to the question and carry the answer forward. If any question remains unanswered or the reason for waiting is unclear, stop without claiming or repeating the question.
5. **Claim.** Check the holder first, including on resume. Stop on another holder or an uncertain handoff, even under a shared handle. Never force a takeover. `claim_task <KEY>` with `lease_minutes: 240`. Renew before expiry and re-claim the same way before Phase 4, before each review round, before each addresser run, before Phase 5, and just before invoking `merge-pr`. A run started with a modifier re-claims at whichever of these points it reaches. A re-claim by the holder renews the lease. If any claim or re-claim shows another holder, report the holder and stop the run without releasing the task.
6. Read the parent project's body when the task body leans on it (`Project: <KEY>`). Read each linked task the body names.

## Temporary milestones

The orchestrator owns the task and its lifecycle checklist. After Entry, check the tasks tool inventory for `manage_plan` on multi-step work, including tasks with subtasks. Refresh or reconnect if advertised but missing. If absent, denied, read-only or offline, keep unsaved steps in context and continue permitted task work. Report any unsynced state at handoff. Never mirror the checklist into task comments, subtasks or the PR ledger. Plan writes never renew the lease, answer a question or change task status.

1. **Find the right run.** Inspect active summaries in `get_item` or the claim. The preview can be partial. On reconnect, before starting a run or when evidence is incomplete, page through `list` with `mine:true`, following `next_cursor` with the same filters (omit `mine` on older servers if needed). Use `get` to verify the saved run ID, task, actor, execution, role and steps against this assignment. Resume only a confirmed active match in the original execution (`you`). Never pick the newest by default, even for the same actor. Leave unrelated runs alone. On ambiguity or failed lookup, stay local and leave existing runs untouched.
2. **Start once** for genuinely new work. For example, send this to `manage_plan` with a fresh request ID and only the phases in scope:

   ```json
   {
     "item": "DKT-12",
     "command": {
       "action": "start",
       "role": "implement",
       "request_id": "example-start",
       "steps": [
         {"title": "Implement and open the PR"},
         {"title": "Review and address findings"},
         {"title": "Verify the candidate"},
         {"title": "Merge the verified PR"}
       ]
     }
   }
   ```

3. **Batch progress.** Keep the task key, run ID, latest revision and stable step IDs in session context. Use the same item/command envelope for `sync` at phase boundaries, such as PR open and verification complete. Send the run ID as `run`, current `revision` and ordered `steps` (1–100), e.g. `[{"id":"<first>","status":"done"},{"id":"<second>","status":"in_progress"}]`. Missing IDs add steps. Omitted steps follow unchanged. Aim for 5–7 plan calls for eight steps in ordinary work. Record only public outcomes and next actions. Exclude private reasoning, secrets, transcripts and per-command logs.
4. **Recover safely.** Use a unique `request_id` for each write that accepts one. After a lost reply retry the identical input from the same execution. On revision conflict, `get`, reconcile edits and use a fresh request ID. After an interruption or owner wait, repeat Entry and reconcile with the task, PR and check evidence before continuing. Leave the run active for a planned resume. Preserve the entry status, run ID, revision, step IDs, remaining work and each worker’s host handle, child run ID and registration request ID in the session handoff. Stop writes on claim loss.
5. **Finish your run** when work concludes or is explicitly abandoned, before releasing the task. For an inline merge, do this after confirming merge success and before the delivery update releases the claim. Releasing to `open` can remove assignment and checklist access. Leave a run active for planned resumption. Sync the actual outcome. Page through `get` with `outstanding:true`. Resolve remaining work or record lasting obligations on durable tasks and explicitly acknowledge reviewed unfinished steps with `acknowledge_unfinished:true`. Then `close` with the run ID, latest revision and status `closed` or `abandoned`. Report sync failures. Apply the delegation checks below before any release under Finishing.

## Delegation

By default tell children outside the payload to report back and leave Docket writes to the lead. Quick lookups, read-only help, independent review and verification create no runs. Give outcomes needing their own owner, deadline or follow-up a durable task.

Register a step only with explicit authorization for a substantive contribution you will verify now. Require control of the launch, `manage_plan` and a separate execution of the same agent with journal access. The host enforces access. A role or prompt grants none. Otherwise keep the default. For external launches, manually forward the assignment and any existing authorized worker brief.

1. **Before launch**, select a pending step by ID in your active run. Save the exact assignment and a fresh request ID. For example, substitute real IDs in this `manage_plan` call:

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

2. **Hand off once.** Save the child run ID before launch and the host handle on receipt. Outside the payload, replace the default Docket instruction with the exact assignment, explicit permission to write only that child journal in Docket and the returned worker brief verbatim. Require the worker to check the assignment and parent step with `get_item({"item":"<KEY>","run":"<child>"})`, then use `manage_plan` to `accept`, update its own steps with `todos` and `finish` only when complete. The worker returns findings, blockers and run ID. It must never claim, edit the parent, release or pass on this assignment. Only separately authorized nested work may repeat this process on a distinct pending step of the accepted child.
3. **Recover by ID.** Replay a lost registration reply with identical input and request ID. Check both host and journal before retrying dispatch. Resume the original worker and run, never launch twice on uncertainty. If launch fails or tools or the brief are missing, confirm the worker cannot still accept and inspect the run. Explicitly abandon an unaccepted child before falling back. For accepted work resume that execution or seek owner reconciliation. If state is unknown, preserve the IDs and report the blocker.
4. **Verify from leaves up.** Refresh the parent revision after registration. Check the exact child is closed with zero outstanding steps and verify its findings before marking the parent step done. Reconcile abandoned work explicitly. Never finish the parent or release with unresolved assignments. Before every release, including inline merge and parking, check the whole delegated tree and pass completed delegate IDs for this task in `release_task.delegate_runs` (up to 16, including reported independent runs). Omit this field when empty. Stop on failed checks. Never retry by dropping IDs.

Children may lack the Docket tools, so pass the task inline. The `forge-author` payload is `Payload: <KEY> <task title>`, followed by exactly two things: the task body verbatim, and any relevant owner answers to the task question or linked request. Omit the rest of the discussion.

The PR description links the task as it would an issue: `Closes <KEY>` only when this PR's diff completes the task, live steps included, and `Part of <KEY>` otherwise. GitHub does not act on either line; `merge-pr` does.

After the PR opens, post `comment_on_item <KEY>` (kind `progress`): `Implementation PR created: <PR URL> — <PR title>`.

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

After a merge, `merge-pr` posts the delivery or progress comment and sets the task's status: see its issue-updates reference, under Docket tasks. Do not release twice. For other terminal paths, including a parked run, check the current holder and release your claim with a concise human-readable `result` and evidence in `details`. Two exceptions release nothing: a stop before Entry step 5, which never claimed, and a stop because another actor holds the task. Otherwise apply the first matching rule:

1. **Pending task question:** preserve `waiting`. Release any remaining claim to `waiting` without repeating the question.
2. **A review-only or address-only run on a task that was in `review` at Entry step 1:** release with status `review` and include the outcome plus `Blocked on <request key>` if it opened an owner request.
3. **The run opened an `Owner request:` task, or is blocked on one:** release with status `waiting` and include `Blocked on <request key>`.
4. **Any other exit:** release with status `open` and a result giving the reason the run stopped.

When only live steps remain after a `Part of <KEY>` merge, open an owner request for them before invoking `merge-pr`, so its release takes rule 3.

Use the task key wherever the ledger would name an issue: `Outcome: awaiting owner — <request key>`.
