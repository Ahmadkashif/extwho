"""Score a model. `score.py test data/train.zip` (Linguist samples set aside) or `score.py rosetta src/extwho/bundled/model.zip`."""
import collections, json, math, re, sys
from pathlib import Path
from extwho.model import load, read_text
from extwho.words import pieces

part, where = sys.argv[1:3]
m = load(where)
H = json.load(open("data/heuristics.json"))
if part == "test":
    asks = [(L, e, p) for L, p, e in json.load(open("data/test.json"))]
else:
    asks = [(L, e, "data/rosetta/" + p) for L, p, es in json.load(open("data/rosetta_pick.json")) for e in es]
names = set(m.count)
base = json.load(open("data/train.json")) + (json.load(open("data/test.json")) if part == "rosetta" else [])
D = [(L, set(pieces(t)), e) for L, p, e in base if L in names and (t := read_text(Path(p).read_bytes())) is not None]
norm = [math.sqrt(sum(m.idf.get(t, 0) ** 2 for t in s)) or 1 for _, s, _ in D]
by = collections.defaultdict(list)
for i, (L, _, _) in enumerate(D): by[L].append(i)
often = collections.defaultdict(collections.Counter)
for L, _, e in D:
    if e: often[e][L] += 1


def rules(e, text):
    def ok(r):
        return (all(ok(x) for x in r.get("and", []))) and (not r.get("any") or any(re.search(p, text, re.M) for p in r["any"])) and (not r.get("none") or not any(re.search(p, text, re.M) for p in r["none"]))
    return next((r["lang"] for r in H.get(e, []) if ok(r)), None)


rows, cache = [], {}
for L, e, p in asks:
    if p not in cache:
        text = read_text(Path(p).read_bytes()) or ""
        cache.clear(); cache[p] = (text, set(pieces(text)), {})
    text, s, sims = cache[p]
    g = m.compare(text, m.endings[e])
    q = math.sqrt(sum(m.idf.get(t, 0) ** 2 for t in s)) or 1
    for c in m.endings[e]:
        if c not in sims: sims[c] = max((sum(m.idf.get(t, 0) ** 2 for t in s & D[i][1]) / q / norm[i] for i in by[c]), default=0)
    near = max(m.endings[e], key=lambda c: sims[c])
    top = g.order[0][0] if g.order else None
    h = rules(e, text[:50000])
    if isinstance(h, list): h = h[0] if len(h) == 1 else None
    rows.append({"ending": e, "true": L, "said": g.language, "best": top, "near": near, "rules": h, "often": often[e].most_common(1)[0][0] if often[e] else None, "samples": m.count.get(L, 0), "path": p.split("/", 2)[2]})
n = len(rows)
out = {"questions": n, "files": len({r["path"] for r in rows}), "answered": sum(r["said"] is not None for r in rows), "right": sum(r["said"] == r["true"] for r in rows)}
out |= {"forced " + k: sum(r[k] == r["true"] for r in rows) for k in ("best", "near", "often")}
out["rules answered"] = sum(r["rules"] is not None for r in rows); out["rules right"] = sum(r["rules"] == r["true"] for r in rows)
out["rules then best"] = sum((r["rules"] or r["best"]) == r["true"] for r in rows)
out["no sample of the true language"] = sum(r["samples"] == 0 for r in rows); out["of these left open"] = sum(r["samples"] == 0 and r["said"] is None for r in rows)
E = collections.defaultdict(lambda: [0, 0, 0, 0, 0, 0])
for r in rows:
    k = E[r["ending"] + " " + r["true"]]; k[0] += 1; k[1] += r["said"] == r["true"]; k[2] += r["said"] is None; k[3] += r["said"] not in (None, r["true"]); k[4] += r["near"] == r["true"]; k[5] += r["rules"] == r["true"]
out["macro over ending and language"] = {"extwho right": round(sum(v[1] / v[0] for v in E.values()) / len(E), 4), "extwho wrong": round(sum(v[3] / v[0] for v in E.values()) / len(E), 4), "nearest": round(sum(v[4] / v[0] for v in E.values()) / len(E), 4), "rules": round(sum(v[5] / v[0] for v in E.values()) / len(E), 4)}
Path("study/" + part + ".json").write_text(json.dumps({"result": out, "each: questions, right, left open, wrong, nearest right, rules right": dict(E), "wrong": [[r["ending"], r["true"], r["said"], r["path"]] for r in rows if r["said"] not in (None, r["true"])]}, indent=1))
print(json.dumps(out, indent=1))
