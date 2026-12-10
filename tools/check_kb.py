#!/usr/bin/env python3
"""Validate the provenance format of public technical KB entries."""

import re
import sys
from datetime import date
from pathlib import Path


DATE = r"\d{4}-\d{2}-\d{2}"
BULLET = re.compile(rf"\(([^();][^()]*)\s*;\s*({DATE})\)\.?$")
TABLE = re.compile(rf"^Sources?:\s+(.+?)\s+\(verified ({DATE})\)\.")


TABLE_CELL = re.compile(r":?-+:?")
TABLE_PIPE = re.compile(r"(?<!\\)\|")


def table_cells(line):
    cells = TABLE_PIPE.split(line.strip())
    if len(cells) == 1:
        return []
    if cells[0] == "":
        cells.pop(0)
    if cells and cells[-1] == "":
        cells.pop()
    return [cell.strip() for cell in cells]


def starts_table(header, delimiter):
    headings = table_cells(header)
    columns = table_cells(delimiter)
    return bool(headings and len(headings) == len(columns)
                and all(TABLE_CELL.fullmatch(cell) for cell in columns))


def valid_date(citation):
    if citation is None or not citation.group(1).strip():
        return False
    try:
        date.fromisoformat(citation.group(2))
    except ValueError:
        return False
    return True


def defects(markdown):
    """Yield line numbers whose entries lack a syntactically valid citation."""
    lines = markdown.splitlines()
    table_source = False
    in_table = False
    for index, line in enumerate(lines):
        if not TABLE_PIPE.search(line):
            in_table = False
        if line.startswith("#"):
            table_source = False
        if line.startswith(("Source:", "Sources:")):
            table_source = valid_date(TABLE.match(line))
            if not table_source:
                yield index + 1, "use a source and a valid (verified YYYY-MM-DD) date"
        elif not in_table and index + 1 < len(lines) and starts_table(line, lines[index + 1]):
            in_table = True
            if not table_source:
                yield index + 1, "give the table a dated source in the same section"
            table_source = False
        elif line.startswith("- "):
            paragraph = [line]
            for continuation in lines[index + 1:]:
                if not continuation.strip() or not continuation.startswith("  "):
                    break
                paragraph.append(continuation.strip())
            if not valid_date(BULLET.search(" ".join(paragraph))):
                yield index + 1, "end the fact with (source; YYYY-MM-DD)"


def main():
    kb = Path(__file__).resolve().parents[1] / "docs/kb"
    status = 0
    for path in sorted(kb.glob("*.md")):
        if path.name == "README.md":
            continue
        for line, problem in defects(path.read_text(encoding="utf-8")):
            print(f"docs/kb/{path.name}:{line}: {problem}", file=sys.stderr)
            status = 1
    return status


if __name__ == "__main__":
    sys.exit(main())
