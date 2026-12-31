#!/bin/sh
# Downloads the Linguist samples and the picked Rosetta Code files into data/ (about 150 MB). Needs git and uv.
set -e
mkdir -p data
[ -d data/linguist ] || { git clone -q --depth 1 --filter=blob:none --sparse https://github.com/github-linguist/linguist data/linguist; (cd data/linguist && git sparse-checkout set samples lib/linguist); }
[ -d data/rosetta ] || git clone -q --depth 1 --filter=blob:none --no-checkout https://github.com/acmeism/RosettaCodeData data/rosetta
(cd data/rosetta && git ls-tree -r -z --name-only HEAD | tr '\0' '\n') > data/rosetta.txt
uv run --no-project --with pyyaml python scripts/prepare.py
python3 scripts/pick_rosetta.py
(cd data/rosetta && git sparse-checkout init --no-cone && git sparse-checkout set --no-cone --stdin < ../rosetta_paths.txt && git checkout -q)
