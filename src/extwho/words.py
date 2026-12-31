"""Cut a file into the pieces that the languages are compared by. The text of comments is left out:
it is often English in every language, and it holds people's names. The comment sign itself stays."""
from __future__ import annotations

import re

LIMIT = 50_000  # characters that are read, as in Linguist
PIECE = re.compile(r"[A-Za-z_][A-Za-z_0-9]*|[^\sA-Za-z_0-9]{1,3}|[0-9]+")
BLOCK = {"/*": "*/", "(*": "*)", "{-": "-}", "<!--": "-->", "#|": "|#", "%{": "%}", "<#": "#>", "--[[": "]]"}
OPEN = re.compile("|".join(re.escape(x) for x in sorted(BLOCK, key=len, reverse=True)))
LINE = re.compile(r"\s*(//+|--+(?!\[\[)|#+(?=\s|$)|;+|%+(?!\{)|\"(?=\s)|'+(?=\s)|\*(?=\s)|!+(?=\s)|dnl\b|(?i:rem)\b|\\(?=\s))")
TAIL = re.compile(r"\s(//|--|#|;;|%)\s")


def uncomment(text: str) -> list[str]:
    """The lines of the file without the words inside comments."""
    out, until = [], ""
    for line in text.splitlines():
        kept = ""
        while line:
            if until:
                a, end, line = line.partition(until)
                if not end:
                    break
                kept += " " + until
                until = ""
                continue
            m = LINE.match(line) if not kept.strip() else None
            if m:
                kept += m[0]
                break
            o, t = OPEN.search(line), TAIL.search(line)
            if t and (not o or t.start() < o.start()):
                kept += line[:t.end()]
                break
            if not o:
                kept += line
                break
            kept += line[:o.end()]
            line, until = line[o.end():], BLOCK[o[0]]
        out.append(kept)
    return out


def pieces(text: str) -> dict[str, int]:
    """Each piece with the number of the first line it stands on. ^ marks the start of a line."""
    out: dict[str, int] = {}
    for n, line in enumerate(uncomment(text[:LIMIT]), 1):
        prev = ""
        for i, m in enumerate(PIECE.finditer(line)):
            t = m[0]
            if t[0].isdigit():
                prev = "0"
                continue
            if len(t) > 24:
                prev = ""
                continue
            out.setdefault(t, n)
            if i == 0:
                out.setdefault("^" + t, n)
            elif prev:
                out.setdefault(prev + " " + t, n)
            prev = t
    return out
