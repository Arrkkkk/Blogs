#!/usr/bin/env bash
# Remove a post folder from local disk while keeping it in the GitHub repo.
# Uses git sparse-checkout, so git does NOT see the folder as deleted.
# Usage: tools/offload.sh <post_folder> [...]
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
[ $# -ge 1 ] || { echo "usage: $0 <post_folder>..."; exit 1; }

git fetch -q origin
for post in "$@"; do
  post="${post%/}"
  [ -d "$post" ] || { echo "skip: $post not present locally"; continue; }
  if [ -n "$(git status --porcelain -- "$post" | grep -v '\.DS_Store' || true)" ]; then
    echo "ABORT: $post has uncommitted changes. Commit & push first."; exit 1
  fi
  if ! git diff --quiet "origin/$(git branch --show-current)" HEAD -- "$post"; then
    echo "ABORT: $post has commits not pushed to origin. Run git push first."; exit 1
  fi
  [ -f .git/info/sparse-checkout ] || { git sparse-checkout init --no-cone; echo '/*' > .git/info/sparse-checkout; }
  grep -qxF "!/$post/" .git/info/sparse-checkout || echo "!/$post/" >> .git/info/sparse-checkout
  echo "offloaded: $post"
done
git sparse-checkout reapply
rm -rf -- "$@" 2>/dev/null || true   # clear leftover ignored files (e.g. .DS_Store)
