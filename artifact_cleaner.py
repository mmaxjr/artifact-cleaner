"""Find old files safely, with dry-run behavior by default."""

from __future__ import annotations

import argparse
import json
import time
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True)
class Artifact:
    path: str
    size: int
    age_days: float


def find_artifacts(root: Path, older_than_days: float, pattern: str = "*") -> list[Artifact]:
    cutoff = time.time() - older_than_days * 86400
    artifacts: list[Artifact] = []
    for path in root.rglob("*"):
        if path.is_file() and path.match(pattern) and path.stat().st_mtime < cutoff:
            stat = path.stat()
            artifacts.append(Artifact(str(path), stat.st_size, (time.time() - stat.st_mtime) / 86400))
    return sorted(artifacts, key=lambda item: item.path)


def remove_artifacts(artifacts: list[Artifact]) -> None:
    for artifact in artifacts:
        Path(artifact.path).unlink()


def main() -> int:
    parser = argparse.ArgumentParser(description="Find old files and optionally remove them")
    parser.add_argument("root", type=Path)
    parser.add_argument("--older-than", type=float, default=30, metavar="DAYS")
    parser.add_argument("--pattern", default="*", help="file pattern to include, such as *.zip")
    parser.add_argument("--json", action="store_true", help="print structured output")
    parser.add_argument("--delete", action="store_true", help="remove matching files")
    parser.add_argument("--confirm", action="store_true", help="confirm deletion")
    args = parser.parse_args()

    if args.older_than < 0:
        parser.error("--older-than must be non-negative")
    if args.delete and not args.confirm:
        parser.error("--delete requires --confirm")

    artifacts = find_artifacts(args.root, args.older_than, args.pattern)
    if args.delete:
        remove_artifacts(artifacts)

    if args.json:
        print(json.dumps([asdict(item) for item in artifacts], indent=2))
    else:
        action = "deleted" if args.delete else "would delete"
        for artifact in artifacts:
            print(f"{action}: {artifact.path} ({artifact.size} bytes, {artifact.age_days:.1f} days old)")
        print(f"{len(artifacts)} artifact(s) found")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
