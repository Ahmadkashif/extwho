"""Design only: compare ways to choose, on the design files, ten folds."""
import collections, hashlib, json, math, sys
from extwho.words import pieces
sh = json.load(open("data/shared.json"))
tr = json.load(open("data/train.json"))
docs = [(L, p, e, set(pieces(open(p, errors="replace", newline="").read()))) for L, p, e in tr]
fold = [hashlib.sha256(p.encode()).digest()[1] % 10 for _, p, _, _ in docs]
allnames = {n for v in sh.values() for n in v}
def run(kind, unig=True, bi=True, a=2.0, cap=1e9, prior=0.0, mindf=2):
    ok = n = 0; res = []
    for f in range(10):
        df = collections.defaultdict(collections.Counter); nl = collections.Counter(); g = collections.Counter()
        T = [d for d, k in zip(docs, fold) if k != f]
        use = lambda t: (bi or " " not in t)
        for L, p, e, s in T:
            nl[L] += 1
            for t in s:
                if use(t): df[L][t] += 1; g[t] += 1
        N = len(T); byext = collections.defaultdict(list)
        for d in T:
            if d[2]: byext[d[2]].append(d)
        idf = {t: math.log(N / c) for t, c in g.items()}
        for (L, p, e, s), k in zip(docs, fold):
            if k != f or not e: continue
            C = [c for c in sh[e] if nl[c]]
            if kind == "major":
                c = collections.Counter(d[0] for d in byext[e]); sc = {x: c[x] for x in C}
            elif kind == "nn":
                sc = {x: 0 for x in C}
                q = sum(idf.get(t, 0) ** 2 for t in s if use(t)) ** .5
                for d in T:
                    if d[0] in sc:
                        v = sum(idf.get(t, 0) ** 2 for t in s & d[3] if use(t)) / (1e-9 + q * sum(idf[t] ** 2 for t in d[3] if use(t)) ** .5)
                        sc[d[0]] = max(sc[d[0]], v)
            elif kind == "cent":
                sc = {}
                for x in C:
                    w = {t: idf[t] * c / nl[x] for t, c in df[x].items()}
                    sc[x] = sum(w.get(t, 0) * idf.get(t, 0) for t in s) / (1e-9 + sum(v * v for v in w.values()) ** .5)
            else:
                sc = {}
                toks = [t for t in s if use(t) and g[t] >= mindf]
                for x in C:
                    v = prior * math.log(nl[x] + 1)
                    for t in toks:
                        bg = (g[t] + .1) / (N + 1)
                        r = (df[x][t] + a * bg) / (nl[x] + a) / bg
                        v += max(-cap, min(cap, math.log(r)))
                    if kind == "nbfull":
                        for t, c in df[x].items():
                            if g[t] >= mindf and t not in s:
                                bg = (g[t] + .1) / (N + 1); pr = min(.999,(c + a * bg) / (nl[x] + a)); v += math.log((1 - pr) / (1 - bg))
                    sc[x] = v
            o = sorted(sc, key=sc.get, reverse=True)
            n += 1; ok += bool(o) and o[0] == L; res.append((L, e, o[:3], [round(sc[x], 2) for x in o[:3]], p))
    return ok / n, res
if __name__ == "__main__":
    for name, kw in [("major", dict(kind="major")), ("nn", dict(kind="nn")), ("nn uni", dict(kind="nn", bi=False)), ("cent", dict(kind="cent")), ("cent uni", dict(kind="cent", bi=False)), ("nb", dict(kind="nb")), ("nb uni", dict(kind="nb", bi=False)),
        ("nb a.5", dict(kind="nb", a=.5)), ("nb a1", dict(kind="nb", a=1)), ("nb a5", dict(kind="nb", a=5)), ("nb a15", dict(kind="nb", a=15)), ("nb cap2", dict(kind="nb", cap=2)), ("nb df1", dict(kind="nb", mindf=1)), ("nb prior2", dict(kind="nb", prior=2)), ("nbfull", dict(kind="nbfull"))]:
        print(name, round(run(**kw)[0], 4), flush=True)
