from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .model import Guess, load, read_text


def show(name: str, g: Guess) -> None:
    print(f"{name}: {g.language or chr(39).join(('can', 't tell'))}, {g.why}")
    if g.clues:
        against = f" rather than {g.against}" if g.against else ""
        print(f"    clues for {g.order[0][0]}{against}: " + ", ".join(f"{'at line start ' if c.start else ''}{c.text} (line {c.line})" for c in g.clues))
    print("    fit: " + ", ".join(f"{x} {v:.2f}" for x, v in g.order[:4]) if g.order else "    no language to compare with")
    if g.unknown:
        print("    may also be, without samples: " + ", ".join(g.unknown))


def main() -> None:
    ap = argparse.ArgumentParser(prog="extwho", description="Works out which language a file is written in when several languages share its ending.")
    ap.add_argument("files", nargs="+", metavar="FILE", help="files to look at, or the word demo")
    ap.add_argument("--as", dest="ending", help="treat the files as if they had this ending, such as .m")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--out", default="demo/index.html", help="where demo writes the page")
    a = ap.parse_args()
    if a.files == ["demo"]:
        from .demo import write
        write(Path(a.out))
        return
    m, rows, open_ = load(), [], False
    for f in a.files:
        try:
            text = read_text(Path(f).read_bytes())
        except OSError as e:
            sys.exit(f"extwho: cannot read {f}: {e.strerror}")
        name = "x." + a.ending.lstrip(".") if a.ending else f
        g = m.guess(name, text) if text is not None else None
        if g is None:
            why = "not a text file" if text is None else "no two languages in the list share this ending"
            rows.append({"file": f, "language": None, "why": why})
            if not a.json:
                print(f"{f}: {why}")
        else:
            rows.append({"file": f} | g.json())
            if not a.json:
                show(f, g)
        open_ |= rows[-1]["language"] is None
    if a.json:
        print(json.dumps(rows, indent=1, ensure_ascii=False))
    sys.exit(1 if open_ else 0)


if __name__ == "__main__":
    main()
