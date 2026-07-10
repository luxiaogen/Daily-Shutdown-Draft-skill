# Daily Shutdown Draft

An installable Codex skill and optional Raycast Script Command for closing a research day with an evidence-based Obsidian draft.

The collector records only Git metadata and paths modified on the selected day. It does not read note bodies, log contents, secrets, browser data, or unrelated home directories.

## What It Creates

By default, the collector scans these roots:

- `~/Desktop/paper/code`
- `~/workspace/papers/code`
- `~/workspace/records` for Obsidian note paths

It creates `~/workspace/records/ai知识库/每日收尾/YYYY-MM-DD-Daily-Shutdown-Draft.md` with:

- active repositories, today's commits, and uncommitted changes;
- modified Obsidian note links;
- modified log-like file paths;
- prompts for completed work, risks, tomorrow's three minimum actions, and knowledge to preserve.

## Install As A Codex Skill

```bash
git clone https://github.com/luxiaogen/Daily-Shutdown-Draft-skill.git \
  ~/.codex/skills/daily-shutdown-draft
```

Restart Codex after installation. Then invoke it with:

```text
Use $daily-shutdown-draft to create today's shutdown draft.
```

To update an existing installation:

```bash
git -C ~/.codex/skills/daily-shutdown-draft pull --ff-only
```

## Use From The Terminal

Preview first. It does not write a note:

```bash
python3 scripts/collect_daily_shutdown.py --dry-run
```

Create today's note after checking the scope:

```bash
python3 scripts/collect_daily_shutdown.py
```

Use a different date or a narrower project scope:

```bash
python3 scripts/collect_daily_shutdown.py \
  --date 2026-07-10 \
  --project-root ~/Desktop/paper/code/baseline/LoDA_ICML2026 \
  --notes-root ~/workspace/records \
  --dry-run
```

The collector never overwrites an existing daily note unless `--force` is explicitly supplied.

## Add To Raycast

1. In Raycast, open **Extensions -> Script Commands -> Add Script Directory**.
2. Select the cloned skill's `scripts/` directory.
3. Run **Daily Shutdown Draft**.
4. Choose **Preview** first, then **Create Obsidian note** after the evidence list looks right.

The Raycast command uses the same defaults and writes only when `Create Obsidian note` is selected.

## Verify

This project uses only the Python standard library.

```bash
python3 -m unittest discover -s tests -v
python3 ~/.codex/skills/.system/skill-creator/scripts/quick_validate.py .
```
