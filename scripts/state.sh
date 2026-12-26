#!/usr/bin/env bash
# Keep the list of sent stories on a branch of its own, so main holds only real work.
#   scripts/state.sh restore   before sending
#   scripts/state.sh save      after sending
set -euo pipefail

branch=digest-state
file=state/seen.json

found=0
git ls-remote --exit-code --heads origin "$branch" > /dev/null || found=$?
if [ "$found" = 0 ]; then
  git fetch --quiet --depth=1 origin "$branch"
elif [ "$found" != 2 ]; then # 2 means the branch does not exist yet
  echo "Cannot reach the repository." >&2
  exit 1
fi

case "$1" in
  restore)
    if [ "$found" = 0 ]; then
      mkdir -p state
      git show FETCH_HEAD:seen.json > "$file"
    fi
    ;;
  save)
    [ -f "$file" ] || exit 0 # nothing was sent
    blob=$(git hash-object -w "$file")
    tree=$(printf '100644 blob %s\tseen.json\n' "$blob" | git mktree)
    if [ "$found" = 0 ]; then
      commit=$(git commit-tree "$tree" -p FETCH_HEAD -m "Remember stories sent today")
    else
      commit=$(git commit-tree "$tree" -m "Remember stories sent today")
    fi
    git push --quiet origin "$commit:refs/heads/$branch"
    ;;
esac
