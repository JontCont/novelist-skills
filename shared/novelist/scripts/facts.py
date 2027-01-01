"""Check canon/facts.json: quotes must be real, and rejected wording must be gone."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


def squash(text: str) -> str:
    return re.sub(r"\s+", "", text)


def load_facts(project: Path) -> list[dict]:
    path = project / "canon/facts.json"
    if not path.exists():
        return []
    facts = json.loads(path.read_text(encoding="utf-8"))["facts"]
    for fact in facts:
        for key in ("id", "subject", "value"):
            if not isinstance(fact.get(key), str) or not fact[key].strip():
                raise ValueError(f"fact needs a non-empty {key}: {fact}")
        if not all(isinstance(word, str) and word.strip() for word in fact.get("wrong", [])):
            raise ValueError(f"{fact['id']}: wrong must list non-empty strings")
    return facts


def check_facts(project: Path, chapters: set[str] | None = None) -> list[tuple[str, int, str]]:
    """Return (chapter, line, message). Limit wording checks to chapters when given."""
    drafts = {path.stem: path.read_text(encoding="utf-8") for path in (project / "chapters/drafts").glob("*.md")}
    problems: list[tuple[str, int, str]] = []
    for fact in load_facts(project):
        for evidence in fact.get("evidence", []):
            chapter, quote = str(evidence["chapter"]), evidence["quote"]
            if chapters is not None and chapter not in chapters:
                continue
            if not squash(quote) or squash(quote) not in squash(drafts.get(chapter, "")):
                problems.append((chapter, 1, f"{fact['id']}: 找不到引用的原文「{quote}」"))
        allowed = {str(chapter) for chapter in fact.get("allow_chapters", [])}
        for chapter, text in sorted(drafts.items()):
            if chapter in allowed or (chapters is not None and chapter not in chapters):
                continue
            for number, line in enumerate(text.splitlines(), 1):
                for word in fact.get("wrong", []):
                    if word in line:
                        problems.append(
                            (chapter, number, f"{fact['id']}: 「{word}」和設定不符，應為：{fact['value']}")
                        )
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    args = parser.parse_args()
    try:
        problems = check_facts(args.project.resolve())
        total = len(load_facts(args.project.resolve()))
    except (OSError, KeyError, TypeError, ValueError) as error:
        parser.error(f"invalid facts: {error}")
    for chapter, line, message in problems:
        print(f"ERROR: {chapter}.md:{line} {message}")
    if not problems:
        print(f"Checked {total} facts.")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
