#!/usr/bin/env python3
"""Store privacy-minimized GitHub maintenance checkpoints."""

from __future__ import annotations

import argparse
import json
import os
import re
import sqlite3
from datetime import datetime, timezone
from pathlib import Path


REPO_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
KINDS = ("issues", "pulls")


def default_state_dir() -> Path:
    override = os.environ.get("GITHUB_RELEASE_MAINTAINER_STATE")
    if override:
        return Path(override).expanduser().resolve()
    return (Path.home() / ".codex" / "github-release-maintainer").resolve()


def validate_repo(value: str) -> str:
    if not REPO_RE.fullmatch(value):
        raise argparse.ArgumentTypeError("repo must use owner/name format")
    return value


def normalize_timestamp(value: str | None = None) -> str:
    if value is None:
        parsed = datetime.now(timezone.utc)
    else:
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError as exc:
            raise ValueError("timestamp must be ISO 8601 with a timezone") from exc
        if parsed.tzinfo is None:
            raise ValueError("timestamp must include a timezone")
        parsed = parsed.astimezone(timezone.utc)
    return parsed.replace(microsecond=0).isoformat().replace("+00:00", "Z")


def database_path(state_dir: Path) -> Path:
    return state_dir / "state.sqlite3"


def read_checkpoint(state_dir: Path, repo: str, kind: str) -> str | None:
    path = database_path(state_dir)
    if not path.exists():
        return None
    with sqlite3.connect(path) as conn:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS checkpoints (repo TEXT NOT NULL, kind TEXT NOT NULL, checked_at TEXT NOT NULL, PRIMARY KEY(repo, kind))"
        )
        row = conn.execute(
            "SELECT checked_at FROM checkpoints WHERE repo=? AND kind=?", (repo, kind)
        ).fetchone()
    return row[0] if row else None


def write_checkpoint(state_dir: Path, repo: str, kind: str, checked_at: str) -> None:
    state_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
    try:
        state_dir.chmod(0o700)
    except OSError:
        pass
    path = database_path(state_dir)
    with sqlite3.connect(path, timeout=5) as conn:
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute(
            "CREATE TABLE IF NOT EXISTS checkpoints (repo TEXT NOT NULL, kind TEXT NOT NULL, checked_at TEXT NOT NULL, PRIMARY KEY(repo, kind))"
        )
        previous = conn.execute(
            "SELECT checked_at FROM checkpoints WHERE repo=? AND kind=?", (repo, kind)
        ).fetchone()
        if previous and checked_at < previous[0]:
            raise ValueError("checkpoint cannot move backward")
        conn.execute(
            "INSERT INTO checkpoints(repo, kind, checked_at) VALUES(?, ?, ?) "
            "ON CONFLICT(repo, kind) DO UPDATE SET checked_at=excluded.checked_at",
            (repo, kind, checked_at),
        )
    try:
        path.chmod(0o600)
    except OSError:
        pass


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state-dir", type=Path, default=default_state_dir())
    subparsers = parser.add_subparsers(dest="command", required=True)

    for command in ("get", "mark"):
        sub = subparsers.add_parser(command)
        sub.add_argument("--repo", required=True, type=validate_repo)
        sub.add_argument("--kind", required=True, choices=KINDS)
        if command == "mark":
            sub.add_argument("--at")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    state_dir = args.state_dir.expanduser().resolve()
    if args.command == "get":
        checked_at = read_checkpoint(state_dir, args.repo, args.kind)
    else:
        try:
            checked_at = normalize_timestamp(args.at)
        except ValueError as exc:
            raise SystemExit(str(exc)) from exc
        try:
            write_checkpoint(state_dir, args.repo, args.kind, checked_at)
        except ValueError as exc:
            raise SystemExit(str(exc)) from exc
    print(json.dumps({"repo": args.repo, "kind": args.kind, "checked_at": checked_at}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
