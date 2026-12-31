"""One word profile for each language. The profile that is closest to the file wins, if it wins clearly."""
from __future__ import annotations

import json
import math
import zipfile
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass, field
from functools import lru_cache
from importlib import resources
from pathlib import Path

from .words import pieces

FLOOR = 0.03  # a second language that fits this badly counts as this good
CLEAR = 1.1   # the best must fit at least this many times as well as the second, plus the floor
KEEP = 2500   # pieces kept in a profile


@dataclass
class Clue:
    text: str
    line: int
    start: bool  # it stands at the start of the line
    weight: float


@dataclass
class Guess:
    language: str | None          # None: can't tell
    why: str
    order: list[tuple[str, float]] = field(default_factory=list)  # languages, closest first
    clues: list[Clue] = field(default_factory=list)
    against: str = ""             # the language that the clues speak against
    unknown: list[str] = field(default_factory=list)  # languages that share the ending, without samples

    def json(self) -> dict:
        return asdict(self)


def fit(docs: list[tuple[str, dict]], keep: int = KEEP) -> tuple[dict, dict]:
    """docs: (language, pieces). Returns the weight of each piece, and a profile for each language."""
    seen = Counter(t for _, d in docs for t in d)
    idf = {t: math.log((len(docs) + 1) / (c + 1)) for t, c in seen.items() if c > 1}
    sums: dict[str, defaultdict] = {}
    for lang, d in docs:
        v = {t: idf[t] for t in d if t in idf}
        n = math.sqrt(sum(x * x for x in v.values())) or 1
        s = sums.setdefault(lang, defaultdict(float))
        for t, x in v.items():
            s[t] += x / n
    profiles = {}
    for lang, s in sums.items():
        n = math.sqrt(sum(x * x for x in s.values())) or 1
        top = sorted(s, key=lambda t: (-s[t], t))[:keep]
        profiles[lang] = {t: s[t] / n for t in top}
    return idf, profiles


class Model:
    def __init__(self, idf: dict, profiles, endings: dict[str, list[str]], count: dict[str, int]):
        self.idf, self.profiles, self.endings, self.count = idf, profiles, endings, count

    def ending(self, name: str) -> str | None:
        low = Path(name).name.lower()
        return next((low[i:] for i in range(len(low)) if low[i] == "." and low[i:] in self.endings), None)

    def compare(self, text: str, languages: list[str]) -> Guess:
        known = [x for x in languages if self.count.get(x)]
        rest = [x for x in languages if not self.count.get(x)]
        p = pieces(text)
        q = {t: self.idf[t] for t in p if t in self.idf}
        n = math.sqrt(sum(x * x for x in q.values())) or 1
        prof = {x: self.profiles[x] for x in known}
        score = {x: sum(v / n * prof[x].get(t, 0) for t, v in q.items()) for x in known}
        order = sorted(score.items(), key=lambda x: (-x[1], x[0]))
        if not p:
            return Guess(None, "the file has no words in it", unknown=rest)
        if not order or order[0][1] == 0:
            return Guess(None, "nothing in it looks like any of the samples", order, unknown=rest)
        best, s = order[0]
        second, t = order[1] if len(order) > 1 else ("", 0.0)
        a, b = prof[best], prof.get(second, {})
        part = {w: v / n * (a.get(w, 0) - b.get(w, 0)) for w, v in q.items()}
        clues, used = [], set()
        for w in sorted(part, key=lambda w: (-part[w], w)):
            show = w.removeprefix("^") if len(w) > 1 else w
            if part[w] <= 0 or len(clues) == 6:
                break
            if used & set(show.split()):  # one clue for each word is enough
                continue
            used |= set(show.split())
            clues.append(Clue(show, p[w], w != show, round(part[w], 5)))
        if s < CLEAR * (t + FLOOR):
            why = f"it fits {best} and {second} about equally well" if t > s / 2 else "it fits none of the samples well enough"
            return Guess(None, why, order, clues, second, rest)
        return Guess(best, f"it is clearly closest to the {best} samples", order, clues, second, rest)

    def guess(self, name: str, text: str) -> Guess | None:
        """None when no two languages share the file's ending."""
        e = self.ending(name)
        return self.compare(text, self.endings[e]) if e else None


class Zipped(dict):
    """Profiles that are read from the zip file when they are first needed."""

    def __init__(self, z: zipfile.ZipFile):
        super().__init__()
        self.z = z

    def __missing__(self, lang: str) -> dict:
        d = json.loads(self.z.read("profiles/" + lang.replace("/", "_") + ".json"))
        self[lang] = {t: x / 1e5 for t, x in d.items()}
        return self[lang]


def save(path: Path, idf: dict, profiles: dict, endings: dict, count: dict) -> None:
    def put(z, name, data):
        z.writestr(zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0)), json.dumps(data, ensure_ascii=False, separators=(",", ":")), zipfile.ZIP_DEFLATED, 9)

    used = {t for p in profiles.values() for t in p}
    with zipfile.ZipFile(path, "w") as z:
        put(z, "weights.json", {t: round(x, 4) for t, x in sorted(idf.items()) if t in used})
        put(z, "endings.json", {"endings": endings, "samples": count})
        for lang, p in sorted(profiles.items()):
            put(z, "profiles/" + lang.replace("/", "_") + ".json", {t: v for t, x in p.items() if (v := round(x * 1e5))})


@lru_cache(1)
def load(path: str | None = None) -> Model:
    z = zipfile.ZipFile(path) if path else zipfile.ZipFile((resources.files("extwho.bundled") / "model.zip").open("rb"))
    e = json.loads(z.read("endings.json"))
    return Model(json.loads(z.read("weights.json")), Zipped(z), e["endings"], e["samples"])


def read_text(data: bytes) -> str | None:
    """None when it isn't text."""
    for mark, code in ((b"\xff\xfe", "utf-16"), (b"\xfe\xff", "utf-16"), (b"\xef\xbb\xbf", "utf-8-sig")):
        if data.startswith(mark):
            return data.decode(code, "replace")
    if b"\0" in data[:8000]:
        return None
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return data.decode("latin-1")
