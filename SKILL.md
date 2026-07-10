---
name: daily-shutdown-draft
description: Create an evidence-based daily shutdown draft from selected research repositories, Obsidian notes, and training-log paths. Use when the user asks to close out the day, create a daily research review, summarize today's coding or experiments, prepare tomorrow's priorities, or write a Daily Shutdown note in Obsidian.
---

# Daily Shutdown Draft

Create a factual daily draft first, then help the user turn it into a short reflection.

## Workflow

1. Confirm the date and the project scope. Default roots are `~/Desktop/paper/code` and `~/workspace/papers/code`; do not scan the entire home directory.
2. Run the collector in preview mode before creating a note:

   ```bash
   python3 scripts/collect_daily_shutdown.py --dry-run
   ```

3. Review the reported repositories, note paths, and log paths with the user. Add `--project-root` or `--log-root` only for directories they place in scope.
4. Create the note after the scope is accepted:

   ```bash
   python3 scripts/collect_daily_shutdown.py
   ```

5. Read the generated draft and fill the reflection sections using evidence. Separate completed work, unresolved risks, and the smallest next actions. Do not invent experiment conclusions.

## Evidence Boundary

The collector reads Git branch/status/commit metadata and file paths with modification times. It does not read note bodies, training-log contents, secrets, browser data, or unrelated home directories.

Use `--force` only when the user explicitly wants to replace an existing draft for that date.

## Useful Commands

Create a draft for another date:

```bash
python3 scripts/collect_daily_shutdown.py --date 2026-07-10
```

Limit the scan to one project and a custom vault:

```bash
python3 scripts/collect_daily_shutdown.py \
  --project-root ~/Desktop/paper/code/baseline/LoDA_ICML2026 \
  --notes-root ~/workspace/records
```

Use `scripts/raycast-daily-shutdown-draft.sh` as a Raycast Script Command for the same preview/create workflow.
