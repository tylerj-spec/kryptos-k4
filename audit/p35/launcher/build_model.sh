#!/usr/bin/env bash
# Rebuild R59's order-6 model from the hash-pinned sources and refuse unless it matches r59/blind/LM_SHA256.
# No target input exists at this point. Usage: build_model.sh OUT_DIR   (writes OUT_DIR/lm6.bin)
set -euo pipefail
out="$1"; root="$(cd "$(dirname "$0")/../../.." && pwd)"
want="$(cut -c1-64 "$root/r59/blind/LM_SHA256")"
if [ -f "$out/lm6.bin" ] && [ "$(sha256sum "$out/lm6.bin" | cut -c1-64)" = "$want" ]; then echo "cached model OK"; exit 0; fi
mkdir -p "$out/raw" "$out/nltk" "$out/corpus"
python3 -I "$root/r59/corpus/build_corpus.py" fetch "$out/raw"
for n in brown webtext inaugural state_union gutenberg; do
  curl -fsSL -o "$out/nltk/$n.zip" "https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/corpora/$n.zip"
done
python3 -I "$root/r59/corpus/build_corpus.py" build "$out/raw" "$out/corpus" "$out/nltk"   # verifies every hash
g++ -O2 -o "$out/lm_build" "$root/r59/blind/lm_build.cpp"
"$out/lm_build" "$out/corpus/train.txt" "$out/lm6.bin" 6
got="$(sha256sum "$out/lm6.bin" | cut -c1-64)"
[ "$got" = "$want" ] || { echo "MODEL DIGEST MISMATCH: $got != $want"; exit 1; }
rm -rf "$out/raw" "$out/nltk" "$out/corpus" "$out/lm_build"
echo "model OK $got"
