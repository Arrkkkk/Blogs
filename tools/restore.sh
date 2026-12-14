#!/usr/bin/env bash
# Bring an offloaded post folder back from GitHub onto local disk.
# Usage: tools/restore.sh <post_folder> [...]   |   tools/restore.sh --all
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
[ -f .git/info/sparse-checkout ] || { echo "nothing offloaded"; exit 0; }
if [ "${1:-}" = "--all" ]; then
  git sparse-checkout disable; echo "restored everything"; exit 0
fi
for post in "$@"; do
  post="${post%/}"
  grep -vxF "!/$post/" .git/info/sparse-checkout > .git/info/sparse-checkout.tmp || true
  mv .git/info/sparse-checkout.tmp .git/info/sparse-checkout
  echo "restored: $post"
done
git pull -q --ff-only || true
git sparse-checkout reapply
