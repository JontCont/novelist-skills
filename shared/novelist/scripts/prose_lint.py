from __future__ import annotations

import argparse
import re
import statistics
from collections import Counter
from pathlib import Path


HANZI = re.compile(r"[\u3400-\u9fff]")
BOLD = re.compile(r"\*\*(.+?)\*\*", re.S)
# Occurrences per 1,000 Chinese characters above which a habit is worth a look.
HABITS = {
    "沒有": (r"沒有|没有", 7.0),
    "像／彷彿（比喻）": (r"(?<![圖影好頭畫偶图头画])[像]|彷彿|仿佛|宛如", 4.0),
    "忽然／突然": (r"忽然|突然", 1.0),
    "不是…而是…": (r"不是[^。！？\n]{1,40}而是", 0.5),
}
SHORT_PARAGRAPH = 12
SHORT_RATIO = 0.35
CHAPTER_NUMBER = re.compile(r"第[一二三四五六七八九十百\d]+章")
RUSHED_RATIO = 0.6
PADDING_RATIO = 0.03


def count_hanzi(text: str) -> int:
    return len(HANZI.findall(text))


def paragraphs(text: str) -> list[str]:
    blocks = [block.strip() for block in re.split(r"\n\s*\n", text)]
    return [block for block in blocks if block and not block.startswith("#")]


def density(text: str, pattern: str) -> tuple[int, float]:
    hits = len(re.findall(pattern, text))
    return hits, hits / max(count_hanzi(text), 1) * 1000


def repeated_share(text: str, size: int = 6) -> tuple[float, list[str]]:
    """Share of six-character runs that repeat, and the most repeated ones."""
    runs = Counter(
        part[start : start + size]
        for part in re.findall(r"[\u3400-\u9fff]+", text)
        for start in range(len(part) - size + 1)
    )
    total = sum(runs.values())
    if total < 500:
        return 0.0, []
    return 1 - len(runs) / total, [run for run, hits in runs.most_common(3) if hits > 2]


def lint(text: str) -> list[str]:
    findings: list[str] = []
    for label, (pattern, limit) in HABITS.items():
        hits, rate = density(text, pattern)
        if hits >= 2 and rate > limit:
            lines = [str(n) for n, line in enumerate(text.splitlines(), 1) if re.search(pattern, line)]
            findings.append(f"{label}: {hits} 次，每千字 {rate:.1f}（參考 {limit:g}）；行 {', '.join(lines)}")
    blocks = paragraphs(text)
    short = [block for block in blocks if count_hanzi(block) <= SHORT_PARAGRAPH and "「" not in block]
    if len(blocks) >= 10 and len(short) / len(blocks) > SHORT_RATIO:
        findings.append(f"短句獨立成段: {len(short)}/{len(blocks)} 段")
    openings = Counter(block[:2] for block in blocks if HANZI.match(block))
    for opening, hits in openings.most_common(3):
        if hits >= 4 and hits / len(blocks) > 0.1:
            findings.append(f"段落常以「{opening}」開頭: {hits} 段")
    share, examples = repeated_share(text)
    if share > PADDING_RATIO:
        findings.append(f"重複字句占 {share:.1%}，可能在灌水；例如：{'、'.join(examples)}")
    leaks = [
        str(n)
        for n, line in enumerate(text.splitlines(), 1)
        if not line.startswith("#") and CHAPTER_NUMBER.search(line)
    ]
    if leaks:
        findings.append(f"正文提到章節編號（出戲）: 行 {', '.join(leaks)}")
    wrapped = sum(len(re.findall(r"[^\n]\n(?=[^\n])", block)) for block in blocks)
    if wrapped:
        findings.append(f"段落中間硬換行: {wrapped} 處")
    return findings


def rushed_chapters(book: Path) -> list[str]:
    """Chapters far shorter than the book's typical chapter, a sign of summary."""
    counts = {
        path.name: count_hanzi(path.read_text(encoding="utf-8"))
        for path in sorted(book.glob("*.md"))
        if re.fullmatch(r"\d+", path.stem)
    }
    if len(counts) < 4:
        return []
    typical = statistics.quantiles(counts.values(), n=4)[2]
    return [
        f"{name} 只有 {count} 字，明顯短於本書常見的 {typical:.0f} 字，可能在趕進度"
        for name, count in counts.items()
        if count < typical * RUSHED_RATIO
    ]


def compare(polished: str, draft: str) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    notes: list[str] = []
    missing = Counter(BOLD.findall(draft)) - Counter(BOLD.findall(polished))
    errors.extend(f"粗體畫面文字遺失或被改: {text}" for text in missing)
    headings = re.findall(r"(?m)^#.*$", draft)
    if headings != re.findall(r"(?m)^#.*$", polished):
        errors.append("章節標題被改動")
    before, after = count_hanzi(draft), count_hanzi(polished)
    ratio = after / max(before, 1)
    notes.append(f"字數 {before} -> {after}（{ratio:.0%}）")
    if not 0.7 <= ratio <= 1.3:
        errors.append("字數變動超過三成，可能動到情節")
    for label, (pattern, _) in HABITS.items():
        notes.append(f"{label} {density(draft, pattern)[0]} -> {density(polished, pattern)[0]}")
    return errors, notes


def main() -> int:
    parser = argparse.ArgumentParser(description="Point out prose habits in one Chinese chapter")
    parser.add_argument("chapter", type=Path)
    parser.add_argument("--against", type=Path, help="original draft to compare with")
    parser.add_argument("--book", type=Path, help="drafts folder; also report rushed chapters")
    args = parser.parse_args()
    try:
        text = args.chapter.read_text(encoding="utf-8")
        draft = args.against.read_text(encoding="utf-8") if args.against else None
        rushed = rushed_chapters(args.book) if args.book else []
    except (OSError, UnicodeDecodeError) as error:
        parser.error(str(error))

    for finding in lint(text):
        print(f"LOOK: {finding}")
    for finding in rushed:
        print(f"LOOK: {finding}")
    if draft is None:
        return 0
    errors, notes = compare(text, draft)
    for note in notes:
        print(f"NOTE: {note}")
    for error in errors:
        print(f"ERROR: {error}")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
