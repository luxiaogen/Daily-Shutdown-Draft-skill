#!/usr/bin/env python3
"""Create an evidence-only Daily Shutdown Draft for an Obsidian vault."""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from pathlib import Path
from typing import Iterable


DEFAULT_PROJECT_ROOTS = (
    Path("~/Desktop/paper/code").expanduser(),
    Path("~/workspace/papers/code").expanduser(),
)
DEFAULT_NOTES_ROOT = Path("~/workspace/records").expanduser()
SKIP_DIRS = {
    ".git",
    ".obsidian",
    ".venv",
    "venv",
    "env",
    "node_modules",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
}
LOG_SUFFIXES = {".log", ".out", ".txt"}


@dataclass(frozen=True)
class RepoActivity:
    path: Path
    branch: str
    commits: tuple[str, ...]
    status: tuple[str, ...]


@dataclass(frozen=True)
class ModifiedFile:
    path: Path
    root: Path


def expand_path(raw_path: str) -> Path:
    return Path(raw_path).expanduser().resolve()


def run_git(repo: Path, *args: str) -> str:
    completed = subprocess.run(
        ["git", "-C", str(repo), *args],
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        check=False,
    )
    return completed.stdout.strip() if completed.returncode == 0 else ""


def walk_paths(root: Path, max_depth: int) -> Iterable[tuple[Path, list[str], list[str]]]:
    if not root.is_dir():
        return

    for current, dirnames, filenames in os.walk(root):
        current_path = Path(current)
        relative_depth = len(current_path.relative_to(root).parts)
        dirnames[:] = sorted(
            name
            for name in dirnames
            if name not in SKIP_DIRS and relative_depth < max_depth
        )
        yield current_path, dirnames, filenames


def iter_repositories(root: Path, max_depth: int) -> Iterable[Path]:
    for current_path, dirnames, _ in walk_paths(root, max_depth):
        git_marker = current_path / ".git"
        if git_marker.is_dir() or git_marker.is_file():
            yield current_path
            dirnames[:] = []


def collect_repositories(roots: Iterable[Path], target_date: date, max_depth: int) -> list[RepoActivity]:
    start = datetime.combine(target_date, time.min).isoformat()
    end = datetime.combine(target_date + timedelta(days=1), time.min).isoformat()
    activities: list[RepoActivity] = []
    seen: set[Path] = set()

    for root in roots:
        for repo in iter_repositories(root, max_depth):
            if repo in seen:
                continue
            seen.add(repo)
            commits = tuple(
                line
                for line in run_git(
                    repo,
                    "log",
                    f"--since={start}",
                    f"--before={end}",
                    "--format=%h %s",
                ).splitlines()
                if line
            )
            status = tuple(
                line for line in run_git(repo, "status", "--short").splitlines() if line
            )
            if not commits and not status:
                continue
            branch = run_git(repo, "branch", "--show-current") or "detached"
            activities.append(RepoActivity(repo, branch, commits, status))

    return sorted(activities, key=lambda item: str(item.path).lower())


def collect_modified_files(
    roots: Iterable[Path], target_date: date, suffixes: set[str], max_depth: int
) -> list[ModifiedFile]:
    results: list[ModifiedFile] = []
    seen: set[Path] = set()

    for root in roots:
        for current_path, _, filenames in walk_paths(root, max_depth):
            for filename in filenames:
                path = current_path / filename
                if path.suffix.lower() not in suffixes or path in seen:
                    continue
                try:
                    modified = datetime.fromtimestamp(path.stat().st_mtime).date()
                except OSError:
                    continue
                if modified == target_date:
                    seen.add(path)
                    results.append(ModifiedFile(path, root))

    return sorted(results, key=lambda item: str(item.path).lower())


def markdown_cell(value: str) -> str:
    return value.replace("|", "\\|").replace("\n", " ")


def note_link(item: ModifiedFile) -> str:
    relative = item.path.relative_to(item.root).with_suffix("")
    return f"[[{relative.as_posix()}]]"


def relative_path(item: ModifiedFile) -> str:
    return item.path.relative_to(item.root).as_posix()


def limited(items: list, max_items: int) -> tuple[list, int]:
    return items[:max_items], max(0, len(items) - max_items)


def render_markdown(
    target_date: date,
    repos: list[RepoActivity],
    notes: list[ModifiedFile],
    logs: list[ModifiedFile],
    max_items: int,
) -> str:
    shown_repos, omitted_repos = limited(repos, max_items)
    shown_notes, omitted_notes = limited(notes, max_items)
    shown_logs, omitted_logs = limited(logs, max_items)
    lines = [
        "---",
        f'title: "Daily Shutdown Draft - {target_date.isoformat()}"',
        f"date: {target_date.isoformat()}",
        "tags:",
        "  - daily-shutdown",
        "  - research",
        "status: draft",
        "---",
        "",
        f"# Daily Shutdown Draft - {target_date.isoformat()}",
        "",
        "> [!abstract] Evidence boundary",
        "> This draft was generated from Git metadata and file paths modified today. It does not read note or log contents.",
        "",
        "## Evidence Collected",
        "",
        "### Active Repositories",
    ]

    if shown_repos:
        lines.extend(["| Repository | Branch | Today commits | Worktree changes |", "|---|---|---:|---:|"])
        for repo in shown_repos:
            lines.append(
                "| "
                f"`{markdown_cell(str(repo.path))}` | `{markdown_cell(repo.branch)}` | "
                f"{len(repo.commits)} | {len(repo.status)} |"
            )
        lines.append("")
        for repo in shown_repos:
            if repo.commits:
                lines.append(f"- `{repo.path.name}` commits: " + "; ".join(repo.commits[:3]))
            if repo.status:
                lines.append(f"- `{repo.path.name}` worktree: " + "; ".join(repo.status[:5]))
        if omitted_repos:
            lines.append(f"- {omitted_repos} more active repositories omitted by max-items.")
    else:
        lines.append("- No commits or uncommitted Git changes found in the selected project roots.")

    lines.extend(["", "### Updated Obsidian Notes"])
    if shown_notes:
        lines.extend(f"- {note_link(note)}" for note in shown_notes)
        if omitted_notes:
            lines.append(f"- {omitted_notes} more notes omitted by max-items.")
    else:
        lines.append("- No Markdown notes modified in the selected vault today.")

    lines.extend(["", "### Updated Logs"])
    if shown_logs:
        lines.extend(f"- `{relative_path(log)}`" for log in shown_logs)
        if omitted_logs:
            lines.append(f"- {omitted_logs} more logs omitted by max-items.")
    else:
        lines.append("- No log-like files modified in the selected log roots today.")

    lines.extend(
        [
            "",
            "## Reflection",
            "",
            "### Completed",
            "- [ ] State the concrete outcome, not just the activity.",
            "",
            "### Evidence and Interpretation",
            "- [ ] Separate observed metrics or code facts from hypotheses.",
            "",
            "### Risks or Open Questions",
            "- [ ] Record blockers, failed runs, or evidence still needed.",
            "",
            "## Tomorrow's Minimum Actions",
            "",
            "1. [ ]",
            "2. [ ]",
            "3. [ ]",
            "",
            "## Knowledge to Preserve",
            "",
            "- [ ] Link a reusable conclusion to the relevant project or paper note.",
            "",
        ]
    )
    return "\n".join(lines)


def default_output(notes_root: Path, target_date: date) -> Path:
    return notes_root / "ai知识库" / "每日收尾" / f"{target_date.isoformat()}-Daily-Shutdown-Draft.md"


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--date", type=date.fromisoformat, default=date.today())
    parser.add_argument("--project-root", action="append", default=[])
    parser.add_argument("--log-root", action="append", default=[])
    parser.add_argument("--notes-root", default=str(DEFAULT_NOTES_ROOT))
    parser.add_argument("--output")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--max-depth", type=int, default=3)
    parser.add_argument("--max-items", type=int, default=20)
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.max_depth < 0 or args.max_items < 1:
        raise SystemExit("--max-depth must be non-negative and --max-items must be positive.")

    project_roots = [expand_path(raw) for raw in args.project_root] or list(DEFAULT_PROJECT_ROOTS)
    notes_root = expand_path(args.notes_root)
    log_roots = [expand_path(raw) for raw in args.log_root] or project_roots
    output = expand_path(args.output) if args.output else default_output(notes_root, args.date)

    repos = collect_repositories(project_roots, args.date, args.max_depth)
    notes = collect_modified_files([notes_root], args.date, {".md"}, args.max_depth + 2)
    logs = collect_modified_files(log_roots, args.date, LOG_SUFFIXES, args.max_depth)
    document = render_markdown(args.date, repos, notes, logs, args.max_items)

    print(f"date: {args.date.isoformat()}")
    print(f"project roots: {len(project_roots)}")
    print(f"active repositories: {len(repos)}")
    print(f"updated notes: {len(notes)}")
    print(f"updated logs: {len(logs)}")
    print(f"output: {output}")

    if args.dry_run:
        print("mode: dry-run (no note written)")
        return 0
    if output.exists() and not args.force:
        raise SystemExit(f"Output already exists: {output}. Use --force to replace it.")

    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(document, encoding="utf-8")
    print("mode: created")
    return 0


if __name__ == "__main__":
    sys.exit(main())
