# extwho

A file called `solve.m` can be MATLAB, Objective-C, Mercury or one of four more languages, and a tool that guesses by the ending treats many files wrongly. extwho reads the file, says which language it is and which words gave it away, and gives no answer when it isn't sure.

![Three files that end in .m, each in another language, with the telling words marked](demo/screenshot.png)

## Quick start

```sh
uv run extwho demo                    # 14 small files, under a second
uv run extwho src/window.m old/*.pl   # any files
uv run extwho --json lib/stack.h
uv run extwho --as .pl unnamed.txt    # treat it as if it ended in .pl
uv run pytest
```

```
window.m: Objective-C, it is clearly closest to the Objective-C samples
    clues for Objective-C rather than Wolfram Language: @ end (line 10), # import (line 1), ...
    fit: Objective-C 0.34, Wolfram Language 0.02, MATLAB 0.02, C 0.01
point.h: can't tell, it fits C and C++ about equally well
```

The exit code is 1 when a file got no answer.

## How it works

1. The ending gives the list of possible languages. 181 endings are shared by two languages or more, according to GitHub's Linguist project.
2. The file is cut into words, signs and pairs of them. Text in comments is left out.
3. Each language has a profile: which pieces its sample files use, with rare pieces counting for more. The closest profile wins (cosine similarity).
4. The best must fit clearly better than the second, by a rule that was chosen on the design files. If not, there is no answer.
5. The clues are the pieces that speak most for the first language against the second.

This is counting, and no language model is used. The profiles come from 1,754 Linguist samples in 285 languages.

## Measured results

Two tests. **Samples:** 408 Linguist sample files, set aside by a hash before any was opened, scored with profiles made from the others. **Rosetta Code:** 2,665 programs from another source, up to 40 for each of 81 languages, scored with the profiles in this repo. Each program is asked about once for every shared ending that its language can have, 4,634 questions in all.

| Method | Samples: answered | of these right | Rosetta Code: answered | of these right |
|---|---|---|---|---|
| **extwho** | 359 of 408 | 97.8% | 3,295 of 4,634 | 96.4% |
| Linguist's hand-written rules | 349 of 408 | 100% | 2,204 of 4,634 | 84.8% |
| Copy the most similar sample | 408 of 408 | 89.0% | 4,634 of 4,634 | 84.5% |
| Most common language of the ending | 408 of 408 | 40.9% | 4,634 of 4,634 | 31.9% |

When every question must be answered:

| Method | Samples | Rosetta Code |
|---|---|---|
| extwho, always taking the closest | 90.4% | **87.3%** |
| Linguist's rules, then extwho | **97.1%** | 85.5% |
| Copy the most similar sample | 89.0% | 84.5% |

- **The matching itself is only a little better than copying the most similar sample.** The gain is in the reasons and in knowing when to stay silent.
- Linguist's rules were written with these same samples as their test, so their 100% says little. I ran its `heuristics.yml` with Python's pattern matcher. This is not all of Linguist, which also has a statistical step.
- 22 of the 408 samples are in a language with no other sample. extwho gave no answer for 17 of them.

**Scored twice.** After the first scoring I saw that the profiles held names of people from comments. I took out the comment text and words from lines about authors, and scored both tests again. This is a rule, and a few names from public sample files are still in the profiles. The rule for "can't tell" did not change. The first scoring gave 335 right of 355 answers on the samples, and 3,061 of 3,153 on Rosetta Code. Both are in `study/`.

## Limits

- Close relatives are hard: SQL dialects, kinds of BASIC, C and C++ headers. It took 20 of 40 ARM programs for another kind of assembly.
- Many languages have only one or two samples. Four have none (Pro\*C, Skip, Skript, Solidity). They are named as possible, and can't be the answer.
- It trusts the ending. A file with a wrong ending can get a wrong answer.
- Short programs often get no answer.
- Rosetta Code programs solve small puzzles, so they are not like everyday project files.
- If you need a label for every file on a big site, use Linguist itself.

## Reproduce

```sh
sh scripts/fetch.sh
uv run python scripts/build.py train data/train.zip
uv run python scripts/build.py all src/extwho/bundled/model.zip
uv run python scripts/score.py test data/train.zip
uv run python scripts/score.py rosetta src/extwho/bundled/model.zip
```

Sources and licences: [DATA_LICENSES.md](DATA_LICENSES.md). The code is MIT.
