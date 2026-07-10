# Daily Shutdown Draft Skill

[简体中文](README.md) | [English](README.en.md)

`Daily Shutdown Draft` is an installable Codex skill with an optional Raycast Script Command. It creates a daily research shutdown draft from Git metadata, Obsidian note paths, and training-log paths modified on the selected day.

The collector reads only Git branch, commit, and worktree metadata plus file paths and modification times. It does not read note bodies, log contents, secrets, browser data, or unrelated personal directories.

## What It Creates

By default, it checks:

- `~/Desktop/paper/code`
- `~/workspace/papers/code`
- Obsidian note paths modified today under `~/workspace/records`

The default output path is:

```text
~/workspace/records/ai知识库/每日收尾/YYYY-MM-DD-Daily-Shutdown-Draft.md
```

The generated draft includes:

- repositories with commits or uncommitted changes, including branch and worktree status;
- links to modified Obsidian notes;
- paths to modified log-like files;
- prompts for completed work, evidence and interpretation, risks, tomorrow's minimum actions, and knowledge to preserve.

## Install As A Codex Skill

### Option 1: Ask Codex To Install From This README (Recommended)

Send the following prompt to Codex:

```text
Please read https://github.com/luxiaogen/Daily-Shutdown-Draft-skill/blob/main/README.en.md
and install daily-shutdown-draft into ~/.codex/skills/daily-shutdown-draft according to its instructions.
If the destination already exists, show me the differences and ask for confirmation instead of overwriting it.
```

This option lets Codex inspect the repository README, confirm the layout and install path, and then perform the installation safely.

### Option 2: Install Directly From The Terminal

```bash
git clone https://github.com/luxiaogen/Daily-Shutdown-Draft-skill.git \
  ~/.codex/skills/daily-shutdown-draft
```

Restart Codex after installation. Then invoke the skill with:

```text
Use $daily-shutdown-draft to create today's daily shutdown draft.
```

### Update An Existing Installation

```bash
git -C ~/.codex/skills/daily-shutdown-draft pull --ff-only
```

## Use From The Terminal

Preview first. Preview reports the scope and output path without creating a note:

```bash
python3 scripts/collect_daily_shutdown.py --dry-run
```

After confirming the scope, create today's Obsidian draft:

```bash
python3 scripts/collect_daily_shutdown.py
```

Use another date or limit the scope to a single project:

```bash
python3 scripts/collect_daily_shutdown.py \
  --date 2026-07-10 \
  --project-root ~/Desktop/paper/code/baseline/LoDA_ICML2026 \
  --notes-root ~/workspace/records \
  --dry-run
```

The collector never overwrites an existing draft unless `--force` is explicitly supplied.

## Add To Raycast

1. In Raycast, open **Extensions -> Script Commands -> Add Script Directory**.
2. Select the cloned skill's `scripts/` directory.
3. Search for and run **Daily Shutdown Draft**.
4. Choose **Preview** first, then choose **Create Obsidian note** after confirming the scope.

The Raycast command uses the same default scope as the terminal script. It writes to Obsidian only when `Create Obsidian note` is selected.

## Verify

The project uses only the Python standard library:

```bash
python3 -m unittest discover -s tests -v
python3 ~/.codex/skills/.system/skill-creator/scripts/quick_validate.py .
```
