#!/usr/bin/env bash
# Finish the local port using the main commit already fetched successfully.
# No network, push, reset, or changes to the conflicted worktree.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
old=65ed1be4ce6e9383dddba7aef4c1bf60dd362a2d
base=163b1995e3310cafc8b3dc1796d787c4497b36d4
port=6dc390ebdff5271634c48721efaf9a3d36f19d35
target=git@github.com:roshanisdebugging/voyageai.git
bundle="$PWD/scripts/diet-port.bundle"
fail() { echo "$*" >&2; exit 1; }
[[ $(git branch --show-current) == diet ]] || fail 'Run from the original diet checkout.'
if [[ $(git rev-parse HEAD) == "$port" ]]; then
    echo 'The new diet commit is already checked out.'
    git remote -v
    exit 0
fi
[[ $(git rev-parse HEAD) == "$old" && $(git rev-parse main) == 6c87c5d25533347b74dac54ade65d96f7f9ad8f9 ]] || fail 'The original branches changed. Stopping.'
[[ $(git remote get-url origin) == git@github.com:ManasWasTaken/cruiser.git ]] || fail 'Unexpected origin.'
[[ -z $(git status --porcelain --untracked-files=no) ]] || fail 'Save tracked changes first.'
if git worktree list --porcelain | grep -qx 'branch refs/heads/main'; then
    fail 'main is already open elsewhere.'
fi
git bundle verify "$bundle"
git fetch --no-tags "$bundle" refs/heads/diet
[[ $(git rev-parse FETCH_HEAD) == "$port" && $(git rev-parse "$port^") == "$base" ]] || fail 'Unexpected port or base.'
git diff --check "$base" "$port"
backup="cruiser-local-$(date +%Y%m%d-%H%M%S)"
git branch "$backup/main" main
git branch "$backup/diet" diet
git for-each-ref --format="create refs/archive/$backup/%(refname:strip=3) %(objectname)" refs/remotes/origin/ | git update-ref --stdin
# Switch before changing refs, so an untracked file collision leaves the old setup intact.
git switch --no-overwrite-ignore --detach "$port"
git remote remove origin
git remote add origin "$target"
git update-ref refs/remotes/origin/main "$base"
git remote set-head origin main
git branch -f main "$base"
git branch --set-upstream-to=origin/main main
git branch -m diet "$backup/original-diet"
git switch --no-track -c diet "$port"
git log -2 --oneline
git remote -v
git status -sb
echo "Original branches saved under $backup. Nothing pushed."
