#!/bin/bash
# On a new cloud CPU workspace, not Zara's laptop. No API keys, billing, or GPU needed.
set -euo pipefail
cd "$(dirname "$0")"
if [[ ! -f qwenrun/epoch-2/adapter_model.safetensors ]]; then gzip -dk qwenrun/epoch-2/adapter_model.safetensors.gz; fi
python -m venv .venv
.venv/bin/python -m pip install --index-url https://download.pytorch.org/whl/cpu 'torch==2.7.1'
.venv/bin/python -m pip install 'transformers==4.51.3' 'peft==0.15.2' 'safetensors>=0.5.3'
mkdir -p qwen
base="https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct/resolve/7ae557604adf67be50417f59c2c2f167def9a775"
for f in config.json tokenizer_config.json tokenizer.json generation_config.json README.md model.safetensors; do
 if [[ ! -s "qwen/$f" ]]; then
  curl -fL --retry 2 "$base/$f" -o "qwen/$f.part"
  mv "qwen/$f.part" "qwen/$f"
 fi
done
echo 'Ready for the fictional low-stakes demonstration.'
