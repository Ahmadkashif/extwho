# Data

## GitHub Linguist

- https://github.com/github-linguist/linguist, commit `ebda35ed17a8c60935e25f0a9845507b1417e479`, fetched 2026-12-31 with `git clone`.
- Licence of the project, from its `LICENSE`, read 2026-12-31: "Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files" (MIT text). Single samples may have licences of their own.
- Used: the sample files, the list of endings (`languages.yml`), and the hand-written rules (`heuristics.yml`, for comparison only).
- In this repo: no sample files. `src/extwho/bundled/model.zip` holds the list of shared endings, and for each language single words and pairs of words with a weight. The text of comments was left out, and so were words from lines about authors, unless at least four languages use them. A few authors' names are still there, where a sample has them in a form that this rule doesn't catch. Linguist's licence stands next to it.

## Rosetta Code

- https://github.com/acmeism/RosettaCodeData, a copy of the programs on https://rosettacode.org, fetched 2026-12-31 with `git clone`, only the 2,665 picked files.
- Licence, from https://rosettacode.org/wiki/Rosetta_Code:Copyrights, read 2026-12-31: "Content, once submitted to this site, becomes available under the GFDL (v1.2), as well as any more permissive license the contributor chooses". The copy on GitHub has no licence file of its own.
- In this repo: none of the programs, only counts and file names. They were used for the test and not for the profiles.

## Written for this project

The 14 small files in `src/extwho/bundled/files/`.
