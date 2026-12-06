#!/usr/bin/env bash
# Synchronize only this repository, with explicit commits and no force-pushes.
set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
cd "$repo_root"

if [[ "$(git rev-parse --show-toplevel)" != "$repo_root" ]]; then
  printf '%s\n' 'Run this helper from its own SDR repository.' >&2
  exit 1
fi
if [[ -n "$(git status --porcelain)" ]]; then
  printf '%s\n' 'Review and commit or intentionally set aside local changes before syncing.' >&2
  exit 1
fi
if ! branch="$(git symbolic-ref --quiet --short HEAD)"; then
  printf '%s\n' 'Detached HEAD: select a branch before syncing.' >&2
  exit 1
fi
if ! git rev-parse --verify HEAD >/dev/null 2>&1; then
  printf '%s\n' 'Create the initial reviewed commit before syncing.' >&2
  exit 1
fi
if ! git remote get-url origin >/dev/null 2>&1; then
  printf '%s\n' 'Configure the Gitea origin remote before syncing.' >&2
  exit 1
fi

git fetch origin --prune
remote_ref="refs/remotes/origin/$branch"
if git show-ref --verify --quiet "$remote_ref"; then
  git merge --ff-only "$remote_ref"
fi
git push --set-upstream origin "HEAD:refs/heads/$branch"
