"""Make a model file. `build.py train|all OUT.zip`: from the design files only, or from every sample."""
import json, re, sys
from collections import Counter
from pathlib import Path
from extwho.model import fit, read_text, save
from extwho.words import pieces
sh = json.load(open("data/shared.json")); names = {n for v in sh.values() for n in v}
files = json.load(open("data/train.json")) + (json.load(open("data/test.json")) if sys.argv[1] == "all" else [])
# People's names: words on lines about authors, and in mail addresses and home folders. They are dropped unless four languages use them.
WHO = re.compile(r"copyright|\(c\)|©|author|maintain|e-?mail|written by|created by|contribut|thanks|credit|signed|user(?:name)?\b", re.I)
MAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+|(?:/home/|/Users/|\\\\Users\\\\|github\.com/)[\w.-]+")
def people(text):
    out = set()
    for line in text.splitlines():
        out |= set(re.findall(r"[A-Za-z_]\w+", line if WHO.search(line) else " ".join(MAIL.findall(line))))
    return out
docs = [(L, pieces(t)) for L, p, _ in sorted(files, key=lambda x: x[1]) if L in names and (t := read_text(Path(p).read_bytes())) is not None]
who = set().union(*(people(read_text(Path(p).read_bytes()) or "") for L, p, _ in files if L in names))
langs = {}
for L, d in docs:
    for t in d:
        if " " not in t: langs.setdefault(t.lstrip("^"), set()).add(L)
FIRST = set('John James Chris Mark Michael Peter Smith Steve Thomas David Robert Daniel Andrew Paul Kevin Brian Richard Alex Linda Mary Anna Alice Jean Jose Hans Lars Erik Eric Ryan Adam Jason Scott Jeff'.split())
drop = {w for w in who if len(langs.get(w, ())) < 4} | FIRST
docs = [(L, {t: 1 for t in d if not drop & set(t.lstrip("^").split())}) for L, d in docs]
print(len(drop), "words dropped as possible names")
idf, prof = fit(docs)
save(Path(sys.argv[2]), idf, prof, sh, dict(sorted(Counter(L for L, _ in docs).items())))
print(len(docs), "files", len(prof), "languages", Path(sys.argv[2]).stat().st_size // 1024, "KB")
