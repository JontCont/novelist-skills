"""Check changed chapters in CI, whichever tool or AI wrote them."""
from __future__ import annotations

import argparse
import re
import sys
from collections import defaultdict
from pathlib import Path

from facts import check_facts
from prose_lint import count_hanzi, lint, rushed_chapters

DRAFT = re.compile(r"^(novels/[^/]+)/chapters/drafts/([^/]+)\.md$")
MAX_CHAPTERS = 5


def escape(text: str) -> str:
    return text.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--added", default="", help="newline-separated paths of new files")
    parser.add_argument("files", nargs="*", help="changed paths relative to the root")
    args = parser.parse_args()
    added = set(args.added.splitlines())
    changed: dict[str, set[str]] = defaultdict(set)
    for name in args.files:
        match = DRAFT.match(name)
        if match and (args.root / name).exists():
            changed[match[1]].add(match[2])

    errors = 0

    def report(level: str, path: str, line: int, message: str) -> None:
        nonlocal errors
        errors += level == "error"
        location = escape(path).replace(",", "%2C").replace(":", "%3A")
        print(f"::{level} file={location},line={line}::{escape(message)}")

    for novel, chapters in sorted(changed.items()):
        project = args.root / novel
        drafts = project / "chapters/drafts"
        new = {chapter for chapter in chapters if f"{novel}/chapters/drafts/{chapter}.md" in added}
        for chapter in sorted(new):
            if not (project / f"chapters/tasks/{chapter}.md").exists():
                report("error", f"{novel}/chapters/drafts/{chapter}.md", 1, "新章節沒有章節任務，請先執行 novelist-chapter 規劃再寫")
        if len(new) > MAX_CHAPTERS:
            report("warning", f"{novel}/chapters/drafts/{min(new)}.md", 1, f"一次新增 {len(new)} 章，容易前後矛盾，建議分批並執行 novelist-audit")
        try:
            for chapter, line, message in check_facts(project, chapters):
                report("error", f"{novel}/chapters/drafts/{chapter}.md", line, message)
        except (OSError, KeyError, TypeError, ValueError) as error:
            report("error", f"{novel}/canon/facts.json", 1, f"事實表格式錯誤：{error}")
        rushed = rushed_chapters(drafts)
        for chapter in sorted(chapters):
            path = f"{novel}/chapters/drafts/{chapter}.md"
            text = (drafts / f"{chapter}.md").read_text(encoding="utf-8")
            notes = lint(text) + [note for note in rushed if note.startswith(f"{chapter}.md ")]
            for note in notes:
                report("warning", path, 1, note)
            print(f"{path}: {count_hanzi(text)} 字")
    if not changed:
        print("沒有章節變更。")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
