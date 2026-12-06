#!/usr/bin/env bash
# Commit reviewed, staged Codex work in the current repository.
set -euo pipefail

if [[ $# -ne 2 ]] || [[ "$1" != '-m' && "$1" != '-F' ]]; then
  printf '%s\n' 'Usage: bash scripts/commit-ai.sh -m "Message" | -F message-file' >&2
  exit 2
fi

git rev-parse --show-toplevel >/dev/null
for state in MERGE_HEAD CHERRY_PICK_HEAD REVERT_HEAD rebase-merge rebase-apply; do
  if [[ -e "$(git rev-parse --git-path "$state")" ]]; then
    printf '%s\n' 'Finish the existing Git operation with its intended attribution first.' >&2
    exit 1
  fi
done

# Scope the identity to this process; preserve the owner's normal Git settings.
export GIT_AUTHOR_NAME='CODEX'
export GIT_AUTHOR_EMAIL='noreply@openai.com'
export GIT_COMMITTER_NAME='CODEX'
export GIT_COMMITTER_EMAIL='noreply@openai.com'

# Shared attribution for owner-directed work across all TRAVBOAT repositories.
exec git -c trailer.ifExists=addIfDifferent -c trailer.ifMissing=add \
  commit --author='CODEX <noreply@openai.com>' \
  --trailer='AI-Generated-By: OpenAI Codex' \
  --trailer='Co-authored-by: Matthew Sunderland <210285349+msunderland78@users.noreply.github.com>' "$@"
