"""Shared endings, the split of the samples, and Linguist's hand-written rules in Python's spelling."""
import collections, hashlib, json, os, re
import yaml

root = "data/linguist/lib/linguist/"
ends = collections.defaultdict(set)
for name, v in yaml.safe_load(open(root + "languages.yml")).items():
    for e in v.get("extensions", []):
        ends[e.lower()].add(name)
sh = {e: sorted(v) for e, v in ends.items() if len(v) > 1}
json.dump(sh, open("data/shared.json", "w"))
files, b = [], "data/linguist/samples"
for lang in sorted(os.listdir(b)):
    for r, _, fs in os.walk(f"{b}/{lang}"):
        for f in sorted(fs):
            if "/filenames" in r:
                continue
            low = f.lower()
            e = next((low[i:] for i in range(1, len(low)) if low[i] == "." and low[i:] in sh), None)
            files.append((lang, f"{r}/{f}", e if e and lang in sh[e] else None))
aside = [a for a in files if a[2] and hashlib.sha256(("extwho" + a[1]).encode()).digest()[0] % 3 == 0]
gone = {a[1] for a in aside}
json.dump(aside, open("data/test.json", "w"))
json.dump([a for a in files if a[1] not in gone], open("data/train.json", "w"))

H = yaml.safe_load(open(root + "heuristics.yml"))
named = H["named_patterns"]


def fix(p):
    p = p.replace("(?-m)", "").replace(r"\h", "[0-9a-fA-F]").replace(r"\z", r"\Z").replace("[[:alpha:]]", "[A-Za-z]").replace("[[:alnum:]]", "[A-Za-z0-9]")
    i = p.find("(?i)")
    return p[:i] + "(?i:" + p[i + 4:] + ")" if i > 0 and p[:i].count("(") == p[:i].count(")") else p


def many(p):
    out = [fix(x) for x in (p if isinstance(p, list) else [p])]
    for x in out:
        re.compile(x, re.M)
    return out


def rule(r):
    o = {}
    if "and" in r: o["and"] = [rule(x) for x in r["and"]]
    if "pattern" in r: o["any"] = many(r["pattern"])
    if "named_pattern" in r: o["any"] = many(named[r["named_pattern"]])
    if "negative_pattern" in r: o["none"] = many(r["negative_pattern"])
    if "language" in r: o["lang"] = r["language"]
    return o


json.dump({e.lower(): [rule(r) for r in d["rules"]] for d in H["disambiguations"] for e in d["extensions"]}, open("data/heuristics.json", "w"))
print(len(sh), "shared endings,", len(files) - len(aside), "files for design,", len(aside), "set aside")
