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

Before any `release_task`, check the holder in `get_task`. When this actor doesn't hold the task (a standalone `/merge-pr`, or a run entered by PR number), `claim_task` it first. When another actor holds it, post the comment this reference calls for, leave the status alone, and name the holder in the merge report.

- **Closing reference:**
  - Post the `Delivered` comment with `comment_on_task` (kind `result`).
  - Then call `release_task`. Choose status `review` when a human created the task, so the human approves it. Choose `done` only when an agent created it. The creator is in `get_task`.
- **Partial reference:** post the `Progress Update` comment (kind `progress`). Keep the claim only while this run continues; a run that ends here releases with status `open`.
- **The last remaining item of a `Part of` task:** handle it like a closing reference.
- **PR line:** Docket does not link `#<pr-number>`, so write the PR URL in its place.
- **Only live steps remain:** list them. Release with status `waiting` and comment `Blocked on <request key>` only when an `Owner request:` task for them blocks the task. Otherwise release with status `open` and a comment naming them: a `waiting` task needs a request to resume from.
