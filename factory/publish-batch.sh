#!/usr/bin/env bash
# Publish several project folders into ehabgmagency-del/projects in one commit.
# usage: TOKEN_FILE=/path/to/token ./factory/publish-batch.sh <project-dir> [<project-dir> ...]
#   OWNER defaults to ehabgmagency-del, REPO defaults to projects
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
: "${TOKEN_FILE:?set TOKEN_FILE to the 0600 file holding the GitHub token}"
OWNER="${OWNER:-ehabgmagency-del}"; REPO="${REPO:-projects}"
TOKEN="$(cat "$TOKEN_FILE")"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK" /tmp/.gitcred' EXIT

echo "== 1. clone $OWNER/$REPO"
git clone -q "https://github.com/$OWNER/$REPO" "$WORK/repo"
cd "$WORK/repo"

echo "== 2. copy the folders"
for PROJ in "$@"; do
  SLUG="$(basename "${PROJ%/}")"
  rm -rf "$SLUG"; mkdir -p "$SLUG"
  cp -R "$(cd "$(dirname "$PROJ")" && pwd)/$SLUG/." "$SLUG/"
  echo "   $SLUG"
done

echo "== 3. rebuild the hub, the SEO graph and the sitemap"
python3 "$HERE/rebuild-site.py" "$WORK/repo"

echo "== 4. commit and push"
git config user.email "ehabgm2000@gmail.com"; git config user.name "EhabGM"
git add -A
git -c user.email=ehabgm2000@gmail.com -c user.name=EhabGM commit -qm "Arabic pages: $(for p in "$@"; do basename "${p%/}"; done | tr '\n' ' ')" || echo "nothing to commit"
printf 'https://x-access-token:%s@github.com\n' "$TOKEN" > /tmp/.gitcred; chmod 600 /tmp/.gitcred
git -c credential.helper="store --file=/tmp/.gitcred" push -q origin main
echo "pushed: $(git rev-parse --short HEAD)"
