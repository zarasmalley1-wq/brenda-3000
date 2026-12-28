#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
# Only owner-created, private file. Never add to GitHub.
[[ -f state/owner.env && -f benchmark_sprite.json ]] || { echo 'Run approved Sprite benchmark and private configuration first.'; exit 2; }
python3 - <<'PY'
import json
d=json.load(open('benchmark_sprite.json'))
if d['median_reply_sec']>15 or d['max_rss_kib']>=.75*int(d['ram'].split()[1]):
    raise SystemExit('STOP: Sprite benchmark gate failed.')
PY
source state/owner.env
exec legacy/.venv/bin/python server.py
