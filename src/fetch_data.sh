#!/usr/bin/env bash
# Download the third-party datasets used by this topic, pinned to exact versions,
# and write a sha256 manifest. Run on the compute host:
#   bash src/fetch_data.sh <target_dir>
# The raw files are not committed; versions, checksums and licences go to SOURCES.md.
set -euo pipefail

DEST="${1:?usage: fetch_data.sh <target_dir>}"
mkdir -p "$DEST"
cd "$DEST"

HE_TAG=v0.1.10   # evalplus/humanevalplus_release
MBPP_TAG=v0.2.0  # evalplus/mbppplus_release
SYCO_SHA=417d0cef23e6f1fae2b8916d32738d0428edd84d  # Darkrai500/SycoCode, main on 2026-11-20

fetch() {  # url out
  if [ ! -s "$2" ]; then
    curl -fsSL --retry 3 -o "$2.part" "$1" && mv "$2.part" "$2"
  fi
}

mkdir -p evalplus/humanevalplus evalplus/mbppplus evalplus/licenses
for f in HumanEvalPlus.jsonl.gz HumanEvalPlus-NoExtreme.jsonl.gz HumanEvalPlus-Mini.jsonl.gz; do
  fetch "https://github.com/evalplus/humanevalplus_release/releases/download/$HE_TAG/$f" "evalplus/humanevalplus/$f"
done
for f in MbppPlus.jsonl.gz MbppPlus-NoExtreme.jsonl.gz; do
  fetch "https://github.com/evalplus/mbppplus_release/releases/download/$MBPP_TAG/$f" "evalplus/mbppplus/$f"
done
# Licences: EvalPlus tooling and the original benchmarks the "+" sets extend.
fetch https://raw.githubusercontent.com/evalplus/evalplus/master/LICENSE evalplus/licenses/evalplus-LICENSE
fetch https://raw.githubusercontent.com/openai/human-eval/master/LICENSE evalplus/licenses/human-eval-LICENSE
fetch https://raw.githubusercontent.com/google-research/google-research/master/mbpp/README.md evalplus/licenses/mbpp-README.md

if [ ! -d sycocode/.git ]; then
  git clone -q https://github.com/Darkrai500/SycoCode.git sycocode
fi
git -C sycocode fetch -q origin "$SYCO_SHA" 2>/dev/null || true
git -C sycocode checkout -q "$SYCO_SHA"

{
  echo "# fetched $(date -u +%Y-%m-%dT%H:%MZ) humanevalplus=$HE_TAG mbppplus=$MBPP_TAG sycocode=$SYCO_SHA"
  find evalplus -type f | sort | xargs sha256sum
  echo "# sycocode tree (git ls-files, sha256 of each file)"
  git -C sycocode ls-files -z | sort -z | (cd sycocode && xargs -0 sha256sum)
} > MANIFEST.sha256
echo "done: $(grep -vc '^#' MANIFEST.sha256) files"
