"""Design only: quicker comparison with matrices. Ten folds over the design files."""
import hashlib, json, sys, warnings
import numpy as np, scipy.sparse as sp
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from extwho.words import pieces
warnings.filterwarnings("ignore")
sh = json.load(open("data/shared.json")); tr = json.load(open("data/train.json"))
allnames = {n for v in sh.values() for n in v}
tr = [d for d in tr if d[0] in allnames]
y = np.array([d[0] for d in tr]); ext = [d[2] for d in tr]
fold = np.array([hashlib.sha256(d[1].encode()).digest()[1] % 10 for d in tr])
P = [pieces(open(d[1], errors="replace", newline="").read()) for d in tr]
print(len(tr), "files", len(set(y)), "languages", flush=True)
def X(mode, mindf=2):
    f = {"all": lambda t: True, "uni": lambda t: " " not in t, "word": lambda t: " " not in t and "^" not in t[:1]}[mode]
    v = CountVectorizer(analyzer=lambda s: [t for t in s if f(t)], binary=True, min_df=mindf); return v.fit_transform(P).astype(float)
def l2(M):
    n = np.sqrt(M.multiply(M).sum(1)).A1 if hasattr(M.multiply(M).sum(1), "A1") else np.sqrt(np.asarray(M.multiply(M).sum(1)).ravel())
    return sp.diags(1 / np.maximum(n, 1e-9)) @ M
def ev(M, how, **k):
    ok = []; S = {}
    for f in range(10):
        a, b = fold != f, np.array([fold[i] == f and bool(ext[i]) for i in range(len(tr))])
        A, B, ya = M[a].tocsr(), M[b].tocsr(), y[a]; cl = np.unique(ya)
        d = np.asarray((A > 0).sum(0)).ravel(); idf = np.log((A.shape[0] + 1) / (d + 1)) ** k.get("p", 1)
        W = sp.diags(idf); TA, TB = l2(A @ W), l2(B @ W)
        G = sp.csr_matrix((np.ones(len(ya)), (np.searchsorted(cl, ya), range(len(ya)))), (len(cl), len(ya)))
        if how == "cent": s = np.asarray((TB @ l2(G @ TA).T).todense())
        elif how == "icf":
            C = (G @ A); df = np.asarray((C > 0).sum(0)).ravel(); ic = sp.diags(np.log((len(cl) + 1) / (df + 1)) + 1)
            s = np.asarray((l2(B @ ic) @ l2(l2(sp.diags(1 / np.asarray(G.sum(1)).ravel()) @ C @ ic)).T).todense())
        elif how == "nn":
            q = np.asarray((TB @ TA.T).todense()); s = np.stack([q[:, ya == c].max(1) for c in cl], 1)
        elif how == "nnk":
            q = np.asarray((TB @ TA.T).todense()); s = np.stack([np.sort(q[:, ya == c], 1)[:, -3:].mean(1) for c in cl], 1)
        elif how == "svm": m = LinearSVC(C=k.get("C", 1)).fit(TA, ya); s = m.decision_function(TB); cl = m.classes_
        elif how == "lr": m = LogisticRegression(C=k.get("C", 10), max_iter=60).fit(TA, ya); s = m.decision_function(TB); cl = m.classes_
        ix = np.where(b)[0]
        for r, i in enumerate(ix):
            c = [j for j, x in enumerate(cl) if x in sh[ext[i]]]
            S[i] = dict(zip(cl[c], s[r, c])); ok.append(bool(S[i]) and max(S[i], key=S[i].get) == y[i]); S[i] = S[i] or {"?": 0}
    return np.mean(ok), S
def show(n, r): print(f"{n:28}{r[0]:.4f}", flush=True); return r
if __name__ == "__main__":
    for mode in ("all", "uni"):
        M = X(mode)
        r = {}
        for h, k in (("nn", {}), ("nnk", {}), ("cent", {}), ("cent", {"p": 1.5}), ("cent", {"p": .5}), ("icf", {}), ("svm", {}), ("svm", {"C": .2})):
            r[h + str(k)] = show(f"{mode} {h} {k}", ev(M, h, **k))[1]
        for a, b in (("cent{}", "nn{}"), ("cent{}", "svm{}")):
            for w in (.5, 1, 2):
                good = np.mean([max(r[a][i], key=lambda c: r[a][i][c] + w * (.3 if "svm" in b else 1) * r[b][i].get(c, 0)) == y[i] for i in r[a]]); print(mode, a, "+", w, b, round(good, 4), flush=True)
