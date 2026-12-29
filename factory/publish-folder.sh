#!/usr/bin/env bash
# Publish one project folder into the shared ehabgmagency-del/projects repo.
# usage: TOKEN_FILE=/path/to/token ./factory/publish-folder.sh <project-dir> <slug> \
#          "<Title EN>" "<Title AR>" "<one-line description EN>" "<one-line description AR>" \
#          ["<Tag EN>" "<Tag AR>"]
#   OWNER defaults to ehabgmagency-del, REPO defaults to projects
#
# The project lands at https://<owner>.github.io/projects/<slug>/
# and a card for it is added to the top of the hub index (newest first).
#
# No `git remote add` here: the repo is cloned, so origin already exists.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
PROJ="${1:?project dir}"; SLUG="${2:?slug}"
TITLE="${3:?title EN}"; TITLE_AR="${4:?title AR}"
DESC="${5:?description EN}"; DESC_AR="${6:?description AR}"
TAG="${7:-Tool}"; TAG_AR="${8:-$TAG}"
: "${TOKEN_FILE:?set TOKEN_FILE to the 0600 file holding the GitHub token}"
OWNER="${OWNER:-ehabgmagency-del}"; REPO="${REPO:-projects}"
TOKEN="$(cat "$TOKEN_FILE")"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK" /tmp/.gitcred' EXIT

echo "== 1. clone $OWNER/$REPO"
git clone -q "https://github.com/$OWNER/$REPO" "$WORK/repo"
cd "$WORK/repo"

echo "== 2. copy $PROJ -> $SLUG/"
rm -rf "$SLUG"; mkdir -p "$SLUG"
cp -R "$(cd "$(dirname "$1")" && pwd)/$(basename "$1")/." "$SLUG/"

echo "== 3. rebuild the hub, the SEO graph and the sitemap"
python3 "$HERE/rebuild-site.py" "$WORK/repo"

echo "== 4. sitemap written by rebuild-site.py"

echo "== 4. commit and push"
git config user.email "ehabgm2000@gmail.com"; git config user.name "EhabGM"
git add -A
git -c user.email=ehabgm2000@gmail.com -c user.name=EhabGM commit -qm "Add $SLUG" || echo "nothing to commit"
printf 'https://x-access-token:%s@github.com\n' "$TOKEN" > /tmp/.gitcred; chmod 600 /tmp/.gitcred
git -c credential.helper="store --file=/tmp/.gitcred" push -q origin main
echo "pushed: $(git rev-parse --short HEAD)"
echo "== 5. live url: https://$OWNER.github.io/$REPO/$SLUG/"
