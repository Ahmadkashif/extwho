"""Choose up to 40 Rosetta Code files for each language that shares an ending with another one there."""
import collections, hashlib, json
sh = json.load(open("data/shared.json"))
names = {n for v in sh.values() for n in v}
SAME = {"C-sharp": "C#", "F-Sharp": "F#", "C++": "C++", "Mathematica": "Wolfram Language", "Coq": "Rocq Prover", "Vim-Script": "Vim script", "V-(Vlang)": "V", "Q": "q", "Jq": "jq", "GML": "Game Maker Language", "NewLISP": "NewLisp", "PL-SQL": "PLSQL", "PL-pgSQL": "PLpgSQL", "SQL-PL": "SQLPL", "Transact-SQL": "TSQL", "Brainf---": "Brainfuck", "MOO": "Moocode", "OpenEdge-Progress": "OpenEdge ABL", "68000-Assembly": "Motorola 68K Assembly", "Visual-Basic": "Visual Basic 6.0", "GW-BASIC": None, "S-lang": None, "MUMPS": "M", "M": None, "Nu": None, "UnixPipes": None}
def lang(d):
    if d in SAME: return SAME[d]
    n = d.replace("-", " ")
    return n if n in names else d if d in names else None
P = collections.defaultdict(list)
for p in open("data/rosetta.txt"):
    s = p.rstrip("\n").split("/")
    if len(s) == 4 and s[0] == "Task" and not s[3].startswith("00-") and (L := lang(s[2])): P[L].append(p.rstrip("\n"))
use = collections.defaultdict(list)
for e, v in sh.items():
    have = [L for L in v if P[L]]
    if len(have) > 1:
        for L in have: use[L].append(e)
out = []
for L in sorted(use):
    fs = sorted(P[L], key=lambda p: hashlib.sha256(("extwho" + p).encode()).digest())[:40]
    out += [[L, p, use[L]] for p in fs]
json.dump(out, open("data/rosetta_pick.json", "w"))
open("data/rosetta_paths.txt", "w").write("".join("/" + p.replace("*","\\*").replace("[","\\[").replace("?","\\?") + "\n" for _, p, _ in out))
print(len(use), "languages", len(out), "files", sum(len(x[2]) for x in out), "questions,", len({e for x in out for e in x[2]}), "endings")
print({L: (len(P[L]), use[L]) for L in sorted(use)})
