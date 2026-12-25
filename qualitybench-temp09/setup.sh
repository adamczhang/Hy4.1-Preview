#!/usr/bin/env bash
set -euo pipefail
git clone --branch v0.4.0 --depth 1 https://github.com/launch80/QualityBench qb-hy41
test "$(git -C qb-hy41 rev-parse HEAD)" = 2f4f3379ed9a452d9cb313b85fa6700b010c3dc7
export QUALITYBENCH_HOME="${QUALITYBENCH_HOME:-$HOME/.cache/qualitybench}"
cd qb-hy41
python3 -m qualitybench setup --tasks bfcl,ifeval,gsm8k,mmlu_pro,needle,humaneval,mbpp,lcb --sandbox docker
for env in bfcl lmeval; do
  uv pip install --python "$QUALITYBENCH_HOME/venvs/$env/bin/python" socksio==1.0.0
done
"$QUALITYBENCH_HOME/venvs/lmeval/bin/python" -m nltk.downloader -d "$QUALITYBENCH_HOME/venvs/lmeval/nltk_data" punkt_tab
