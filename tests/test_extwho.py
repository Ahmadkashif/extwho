import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

from extwho.demo import SHOWN
from extwho.model import Model, fit, load, read_text, save
from extwho.words import pieces, uncomment

FILES = Path(__file__).parents[1] / "src/extwho/bundled/files"


# 1. It names the language
@pytest.mark.parametrize("name,true", [x for x in SHOWN if x[0] != "point.h"])
def test_example_files(name, true):
    assert load().guess(name, (FILES / name).read_text()).language == true


def test_the_same_text_under_another_ending():
    m = load()
    perl = (FILES / "count.pl").read_text()
    assert m.guess("a.pm", perl).language == "Perl" and m.guess("a.PL", perl).language == "Perl"
    # It only chooses between the languages of the ending. V code named .d is taken for D. The README says so.
    assert "V" not in dict(m.guess("a.d", (FILES / "main.v").read_text()).order)


# 2. Clues
def test_clues_stand_where_they_say():
    m = load()
    for name, _ in SHOWN:
        text = (FILES / name).read_text()
        lines = text.split("\n")
        g = m.guess(name, text)
        assert g.clues
        for c in g.clues:
            assert re.search(r"\s*".join(map(re.escape, c.text.split(" "))), lines[c.line - 1])
        assert [c.weight for c in g.clues] == sorted((c.weight for c in g.clues), reverse=True)


# 3. It stays silent when it should
@pytest.mark.parametrize("text", ["", "\n \n", "12 34\n", "int x;\n", "zzqx vvkw\n", (FILES / "point.h").read_text()])
def test_no_answer(text):
    g = load().guess("a.h", text)
    assert g.language is None and g.why


def test_languages_without_samples_are_named():
    g = load().guess("a.sol", "pragma solidity ^0.8.0;\ncontract A { uint public x; }\n")
    assert "Solidity" in g.unknown and g.language is None


def test_an_even_mix_gets_no_answer():
    m = load()
    text = "".join((FILES / f).read_text() for f in ("shapes.fs", "stars.fs"))
    g = m.guess("a.fs", text)
    assert g.language is None or g.order[0][1] >= 1.1 * (g.order[1][1] + 0.03)


# 4. Comments and names
def test_words_in_comments_are_ignored():
    text = "/* Written by Someone\n   Else */\nint a; // trailing Words here\n# plain Remark\n#include <x.h>\n{- Hidden -} b\n<!-- Gone\nstill Gone --> c\n"
    p = pieces(text)
    assert not {"Written", "Someone", "Else", "trailing", "Words", "Remark", "Hidden", "Gone"} & set(p)
    assert {"int", "a", "include", "b", "c", "//", "/*"} <= set(p) and p["include"] == 5 and p["c"] == 8


def test_an_unclosed_comment_does_no_harm():
    assert uncomment("a /* b\nc\nd") == ["a /*", "", ""]
    pieces("/*" * 20000)


def test_profiles_hold_no_mail_addresses():
    m = load()
    assert not [t for t in m.idf if re.search(r"\w@\w+\.", t)]


# 5. The model file
def test_fit_and_save(tmp_path):
    docs = [("A", pieces(f"begin x{i} end")) for i in range(3)] + [("B", pieces(f"fn y{i} {{ }}")) for i in range(3)]
    idf, prof = fit(docs)
    assert "x1" not in idf and "begin" in idf  # a word seen in one file only is not kept
    save(tmp_path / "m.zip", idf, prof, {".q": ["A", "B", "C++/D"]}, {"A": 3, "B": 3})
    m = load.__wrapped__(tmp_path / "m.zip")
    assert m.guess("z.q", "fn z { }").language == "B" and m.guess("z.q", "begin end").unknown == ["C++/D"]


def test_reading_bytes():
    assert read_text("héllo".encode("latin-1")) == "héllo" and read_text("hi".encode("utf-16")) == "hi"
    assert read_text(b"\xef\xbb\xbfhi") == "hi" and read_text(b"\x7fELF\0\0") is None


# 6. The program and the demo
def cli(*a):
    return subprocess.run([sys.executable, "-m", "extwho.cli", *map(str, a)], capture_output=True, text=True)


def test_program(tmp_path):
    r = cli(FILES / "window.m", FILES / "stars.fs")
    assert r.returncode == 0 and "Objective-C" in r.stdout and "(line 1)" in r.stdout
    r = cli(FILES / "point.h", "--json")
    assert r.returncode == 1 and json.loads(r.stdout)[0]["language"] is None
    (tmp_path / "a.xyz").write_text("x")
    (tmp_path / "b.m").write_bytes(b"\0\1")
    r = cli(tmp_path / "a.xyz", tmp_path / "b.m")
    assert "no two languages" in r.stdout and "not a text file" in r.stdout
    assert "Prolog" in cli(FILES / "family.pl", "--as", ".pro").stdout
    assert "cannot read" in cli(tmp_path / "no.m").stderr


def test_demo(tmp_path):
    p = tmp_path / "x.html"
    assert cli("demo", "--out", p).returncode == 0
    t = p.read_text()
    assert "{{" not in t and not re.search(r'(?:src|href)="http', t)


def test_results_match_the_study():
    base = Path(__file__).parents[1]
    r = json.loads((base / "src/extwho/bundled/results.json").read_text())
    for a, b in (("samples", "test"), ("rosetta", "rosetta")):
        s = json.loads((base / f"study/{b}.json").read_text())["result"]
        assert [r[a][k] for k in ("n", "answered", "right", "best", "near", "rules_right")] == [s[k] for k in ("questions", "answered", "right", "forced best", "forced near", "rules right")]
