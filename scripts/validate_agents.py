"""فحص بنية وكلاء maged code: وجود المواصفة والحقول الإلزامية."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

REQUIRED_FRONTMATTER = ("name:", "role:", "tools:", "limits:")


def agent_dirs(root: Path) -> list[tuple[Path, bool]]:
    """Return (directory, is_template) pairs for every agent definition."""
    base = root / "agents"
    if not base.is_dir():
        return []
    found: list[tuple[Path, bool]] = []
    for d in sorted(base.iterdir()):
        if not d.is_dir():
            continue
        if d.name == "templates":
            for t in sorted(d.iterdir()):
                if t.is_dir():
                    found.append((t, True))
        else:
            found.append((d, False))
    return found


def validate(root: Path, strict: bool) -> int:
    problems: list[str] = []
    for agent, is_template in agent_dirs(root):
        agent_md = agent / "agent.md"
        if not agent_md.is_file():
            problems.append(f"{agent.name}: missing agent.md")
            continue
        text = agent_md.read_text(encoding="utf-8")
        if not text.startswith("---"):
            problems.append(f"{agent.name}: missing front-matter")
            continue
        front = text.split("---", 2)[1]
        for field in REQUIRED_FRONTMATTER:
            if field not in front:
                problems.append(f"{agent.name}: missing field {field}")
        spec = root / "specs" / f"{agent.name}.md"
        if is_template:
            spec = root / "specs" / "templates" / "agent-spec.md"
            label = f"templates/{agent.name}"
        else:
            label = agent.name
        if not spec.is_file():
            problems.append(f"{label}: missing spec {spec.relative_to(root)}")
        context = agent / "context.md"
        if not context.is_file():
            problems.append(f"{label}: missing context.md")
        elif strict and not is_template and re.search(r"<.+.>", context.read_text(encoding="utf-8")):
            problems.append(f"{label}: context.md still has placeholders")
    for problem in problems:
        print(f"ERROR: {problem}")
    print(f"checked {len(agent_dirs(root))} agents")
    return 1 if problems else 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--strict", action="store_true")
    parser.add_argument("--root", default=".")
    args = parser.parse_args()
    return validate(Path(args.root).resolve(), args.strict)


if __name__ == "__main__":
    sys.exit(main())
