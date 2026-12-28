#!/usr/bin/env bash
# Run interactively as Sprite owner. No GitHub credentials go into Sprite.
set -euo pipefail
cd "$(dirname "$0")"
umask 077
mkdir -p state
read -r -p 'Exact HTTPS main Sprite origin (no path): ' origin
if [[ ! "$origin" =~ ^https://[a-zA-Z0-9.-]+\.sprites\.app$ ]]; then echo 'Not a valid Sprites origin'; exit 2; fi
read -r -s -p 'Choose NEW random demo-only owner password (at least 24 chars): ' pass; echo
if (( ${#pass}<24 )); then echo 'Too short'; exit 2; fi
if [[ -e state/owner.env ]]; then echo 'Existing owner config left unchanged.'; exit 2; fi
printf 'export BR_MODE=live\nexport BR_PUBLIC_ORIGIN=%q\nexport BR_OWNER_PASSWORD=%q\nexport BR_MAX_MODEL_CALLS_PER_DAY=12\nexport BR_MAX_MODEL_CALLS_TOTAL=24\nexport BR_THREADS=4\nexport BR_HOST=0.0.0.0\nexport BR_PORT=8080\n' "$origin" "$pass" > state/owner.env
chmod 600 state/owner.env;unset pass
echo 'Owner-only local configuration saved. No credential was printed.'
