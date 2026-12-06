# Issue Updates on Merge

Read this reference when the PR references `#N` or a Docket task key such as `DKT-12` (closing or partial references). Docket keys follow [Docket tasks](#docket-tasks) at the end.

From the PR title and description, find closing references (`Closes`/`Fixes`/`Resolves #N`, case-insensitive) and partial references (`Relates to`/`Part of #N`). For each, `gh issue view <N> --json state,title` and comment:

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

- **Closing reference:**
  - Post the `Delivered` comment with `comment_on_task` (kind `result`).
  - Then call `release_task` with status `review` for a task a human created, or `done` for one an agent created (the creator is in `get_task`).
  - Docket's review gate leaves the human's approval to the human.
- **Partial reference:** post the `Progress Update` comment (kind `progress`), and keep the task's claim if this run continues.
- **The last remaining item of a `Part of` task:** handle it like a closing reference.
- **Only live steps remain:** list them, then `release_task` with status `waiting` and a `question` comment asking the owner to run them.
