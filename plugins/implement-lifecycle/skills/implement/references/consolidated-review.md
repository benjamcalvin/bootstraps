# Consolidated review comment

Post once per round after refereeing. When reviewers found nothing, use only this line, giving the actual next step (or “Review complete” for review-only).

**Review Round <N> — PASS** · <risk> · <count> reviewer(s) · Reviewed `<sha>`. No findings. <Next step>.

Otherwise give each distinct finding one row, including rejected and deferred findings. Show the example before the decision, marking predictions explicitly. Identify all contributing reviewers. Omit the details block unless a disagreement or trade-off needs explanation.

```markdown
## Review Round <N> — <accepted count> accepted · <risk> · <sha>

### Reviewer Findings
| # | Finding | Reviewer | Reviewer Severity | Decision |
|---|---------|----------|-------------------|----------|
| 1 | <file:line, entry point/input, expected → observed or predicted effect, smallest remedy> | <focus> | <severity> | <accept / reject / defer> |

<details>
<summary>Referee reasoning</summary>

| # | Reasoning / smallest remedy |
|---|-----------------------------|
| 1 | <evidence behind the decision> |

</details>
```
