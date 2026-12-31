"""Look at the bundled example files and write the page."""
from __future__ import annotations

import json
import time
from importlib import resources
from pathlib import Path

from .model import load

SHOWN = [("average.m", "MATLAB"), ("window.m", "Objective-C"), ("hello.m", "Mercury"), ("stars.fs", "Forth"), ("shapes.fs", "F#"), ("light.fs", "GLSL"),
         ("counter.v", "Verilog"), ("plus.v", "Rocq Prover"), ("main.v", "V"), ("count.pl", "Perl"), ("family.pl", "Prolog"),
         ("stack.h", "C++"), ("button.h", "Objective-C"), ("point.h", "C")]


def write(out: Path) -> None:
    base, m, t0, files = resources.files("extwho.bundled"), load(), time.time(), []
    for name, true in SHOWN:
        text = (base / "files" / name).read_text()
        g = m.guess(name, text)
        files.append(g.json() | {"name": name, "ending": m.ending(name), "true": true, "text": text, "order": [[x, round(v, 3)] for x, v in g.order[:3]]})
        print(f"  {name:12} {g.language or 'can not tell: ' + g.why}")
    print(f"{len(files)} small files, written for this demo, in {time.time() - t0:.1f} s\n")
    r = json.loads((base / "results.json").read_text())
    s, o = r["samples"], r["rosetta"]
    print(f"Recorded on {r['measured']}, Linguist samples set aside: answered {s['answered']} of {s['n']}, right {s['right']} ({s['right'] / s['answered']:.1%} of the answers)")
    print(f"Recorded on {r['measured']}, Rosetta Code: answered {o['answered']:,} of {o['n']:,}, right {o['right']:,} ({o['right'] / o['answered']:.1%} of the answers)")
    page = (base / "page.html").read_text()
    data = json.dumps({"files": files, "results": r, "sharing": {e: m.endings[e] for e in {f["ending"] for f in files}}}, ensure_ascii=False, sort_keys=True, separators=(",", ":")).replace("</", "<\\/")
    page = page.replace("{{ENDINGS}}", str(len(m.endings))).replace("{{LANGS}}", str(len(m.count))).replace("{{DATE}}", r["measured"]).replace("{{DATA}}", data)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page)
    print("Page:", out)
