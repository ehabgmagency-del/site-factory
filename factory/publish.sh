#!/usr/bin/env bash
# Publish one project folder to a new public GitHub repo, then enable Pages.
# usage: TOKEN_FILE=/path/to/token ./factory/publish.sh <project-dir> <repo-name> "<description>"
#   NO_PAGES=1  skip enabling Pages (for a docs-only repo)
#   OWNER       defaults to ehabgmagency-del
set -euo pipefail
PROJ="${1:?project dir}"; REPO="${2:?repo name}"; DESC="${3:-A small free tool by EhabGM}"
: "${TOKEN_FILE:?set TOKEN_FILE to the 0600 file holding the GitHub token}"
OWNER="${OWNER:-ehabgmagency-del}"
TOKEN="$(cat "$TOKEN_FILE")"
API="https://api.github.com"

echo "== 1. repo"
curl -sS -X POST "$API/user/repos" \
  -H "Authorization: Bearer $TOKEN" -H "Accept: application/vnd.github+json" \
  -d "{\"name\":\"$REPO\",\"description\":\"$DESC\",\"private\":false,\"has_issues\":true,\"has_wiki\":false}" \
  -o /tmp/repo.json -w "create repo: %{http_code}\n"
jq -r '.full_name // .message' /tmp/repo.json

echo "== 2. commit and push"
cd "$PROJ"
[ -d .git ] || git init -q -b main
printf 'https://x-access-token:%s@github.com\n' "$TOKEN" > /tmp/.gitcred; chmod 600 /tmp/.gitcred
git config user.email "ehabgm2000@gmail.com"; git config user.name "EhabGM"
git add -A
git -c user.email=ehabgm2000@gmail.com -c user.name=EhabGM commit -qm "Initial version" || true
git remote remove origin 2>/dev/null || true
git remote add origin "https://github.com/$OWNER/$REPO.git"
git -c credential.helper="store --file=/tmp/.gitcred" push -q -u origin main
echo "pushed: $(git rev-parse --short HEAD)"
rm -f /tmp/.gitcred

if [ "${NO_PAGES:-0}" = "1" ]; then echo "== pages skipped"; exit 0; fi
echo "== 3. enable Pages"
curl -sS -X POST "$API/repos/$OWNER/$REPO/pages" \
  -H "Authorization: Bearer $TOKEN" -H "Accept: application/vnd.github+json" \
  -d '{"source":{"branch":"main","path":"/"}}' -o /tmp/pages.json -w "enable pages: %{http_code}\n"
jq -r '.html_url // .message' /tmp/pages.json
echo "== 4. live url: https://$OWNER.github.io/$REPO/"
