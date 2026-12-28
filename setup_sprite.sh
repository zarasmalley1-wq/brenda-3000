#!/usr/bin/env bash
# Run on the owner's specifically approved Sprite only, AFTER checking free credit.
# No account actions, spend, connector changes or public URL changes here.
set -euo pipefail
cd "$(dirname "$0")"
echo '--- Sprite resource preflight ---'
uname -a; nproc; free -h; df -h .
python3 - <<'PY'
from pathlib import Path
m={x.split(':')[0]:int(x.split()[1]) for x in Path('/proc/meminfo').read_text().splitlines() if x.split(':')[0] in ('MemTotal','MemAvailable')}
if m['MemTotal']<5*1024*1024:
    raise SystemExit('STOP: insufficient reported RAM for the original FP32 model. Tell Zara; no alternative without approval.')
if m['MemAvailable']<4*1024*1024:
    print('WARNING: low MemAvailable; check Sprite balloon/cgroup usage before full benchmark.')
p=Path('/sys/fs/cgroup/memory.max')
if p.exists() and p.read_text().strip()!='max' and int(p.read_text().strip())<5*1024**3:
    raise SystemExit('STOP: cgroup memory ceiling below 5 GiB.')
PY
# Match the prior training/runtime Python version. Avoid silent substitution.
if command -v python3.11 >/dev/null; then PYTHON=python3.11
elif command -v uv >/dev/null; then
  PYTHON=$(uv python find 3.11 2>/dev/null || true)
  if [[ -z "$PYTHON" ]]; then echo 'STOP: Python 3.11 absent. Check budget before uv python install 3.11.'; exit 2; fi
else echo 'STOP: Python 3.11 absent, no uv installed. Do not provision blindly.'; exit 2; fi
# Restore the bit-identical compressed adapter from GitHub.
if [[ ! -f legacy/qwenrun/epoch-2/adapter_model.safetensors ]]; then gzip -dk legacy/qwenrun/epoch-2/adapter_model.safetensors.gz; fi
# Original adapter provenance: exact existing adapter checksum.
echo '56028b691940f54fc87c1fa7330ce3e568ae5891a4e57aafa00be21ab788e3f0  legacy/qwenrun/epoch-2/adapter_model.safetensors' | sha256sum --check -
if [[ ! -x legacy/.venv/bin/python ]]; then
  if command -v uv >/dev/null; then
    uv venv --python "$PYTHON" legacy/.venv
    uv pip install --python legacy/.venv/bin/python --index-url https://download.pytorch.org/whl/cpu 'torch==2.7.1'
    uv pip install --python legacy/.venv/bin/python 'transformers==4.51.3' 'peft==0.15.2' 'safetensors==0.5.3'
  else
    "$PYTHON" -m venv legacy/.venv
    legacy/.venv/bin/python -m pip install --no-cache-dir --index-url https://download.pytorch.org/whl/cpu 'torch==2.7.1'
    legacy/.venv/bin/python -m pip install --no-cache-dir 'transformers==4.51.3' 'peft==0.15.2' 'safetensors==0.5.3'
  fi
fi
mkdir -p legacy/qwen
base='https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct/resolve/7ae557604adf67be50417f59c2c2f167def9a775'
for f in config.json tokenizer_config.json tokenizer.json generation_config.json LICENSE model.safetensors; do
 if [[ ! -s "legacy/qwen/$f" ]]; then
   curl -fL --retry 1 "$base/$f" -o "legacy/qwen/$f.part"
   mv "legacy/qwen/$f.part" "legacy/qwen/$f"
 fi
done
echo 'fdf756fa7fcbe7404d5c60e26bff1a0c8b8aa1f72ced49e7dd0210fe288fb7fe  legacy/qwen/model.safetensors' | sha256sum --check -
# Speed and RAM measured before exposing a public service.
BR_THREADS=4 legacy/.venv/bin/python benchmark.py
