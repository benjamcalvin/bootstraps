# Issue Updates on Merge

Read this reference when the PR references `#N` or a Docket task key such as `DKT-12` (closing or partial references). Docket keys follow [Docket tasks](#docket-tasks) at the end.

From the PR title and description, find closing references (`Closes`/`Fixes`/`Resolves #N`, case-insensitive) and partial references (`Relates to`/`Part of #N`). For each `#N`, `gh issue view <N> --json state,title` and comment:

## Closing References (`Closes #N`, `Fixes #N`, `Resolves #N`)

```markdown
## Delivered

**PR:** #<pr-number> — <PR title>

### Changes delivered
- <bullet summary>

This PR fully addresses this issue.
```

## Partial References (`Part of #N`, `Relates to #N`)

```markdown
## Progress Update

**PR:** #<pr-number> — <PR title>

### Changes delivered
- <bullet summary>

### Remaining work
<Remaining items, or "See issue description for remaining scope.">
```

If this PR delivers the last remaining item of a `Part of #N` issue (every criterion met, every listed live step done), post the `Delivered` comment instead and close it with `gh issue close <N>`. If only live steps remain, name them under Remaining work and leave the issue open.

## Docket tasks

A Docket key (`<KEY>-<n>`) in a `Closes` or `Part of` line is a task, not an issue. Use the Docket MCP tools. If they are not connected, name each key in the merge report as not updated.

Read `get_item` with the task key in `item` first. Release only the lifecycle claim you own. For standalone merges or additional linked tasks, claim only eligible, unheld work you are authorized to deliver, with `lease_minutes: 240`. Never `complete_task` a task you do not hold, take over another session's claim (stop on `held by another execution`) or disturb a pending question, an existing review or a terminal status. When you cannot release, leave the status alone and report why, including any other holder. Then post the relevant update as a comment where permitted.

After a successful inline merge, let the calling orchestrator finish its concluding checklist, synced in full order, before any release. Leave a run active only for a planned resume. Apply the calling lead’s delegation checks from `docket-task.md` before every inline release. Include its verified `delegate_runs` for that task and stop on unresolved assignments or failed checks. Standalone merges leave checklists alone.

A release `result` is the only delivery update, never also a `Delivered` comment. Never release to `open` after a merge.

- **Closing reference or last remaining item of a partial task:** pass a concise `Delivered` summary as `release_task.result`, with evidence in `details`. Use status `review` for human-created or pool work and `done` for your own eligible tasks. Respect the review gate.
- **Partial reference:** the run continues only when this same session will work the task again before it ends, such as the next chunk in this run. Then keep the claim and post a `Progress Update` as a `progress` comment with `body` and `extend_lease_minutes: 240`. Otherwise release with status `review` and summarize delivery and remaining work in `result`.
- **Only live steps remain:** list them. When an `Owner request:` task for them blocks the task, release with status `waiting` and include `Blocked on <request key>` in the result. Otherwise use the partial rule.
- Include the PR URL in each update. Check the release response and report skipped updates.
