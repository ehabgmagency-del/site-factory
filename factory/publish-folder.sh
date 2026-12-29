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

echo "== 3. add the card to the hub index"
python3 - "$SLUG" "$TITLE" "$TITLE_AR" "$DESC" "$DESC_AR" "$TAG" "$TAG_AR" <<'PY'
import sys, re
slug, title, title_ar, desc, desc_ar, tag, tag_ar = sys.argv[1:8]
p='index.html'
s=open(p, encoding='utf-8').read()
m=re.search(r'(<div class="cards" id="cards">\s*\n)', s)
assert m, 'hub index cards container not found'
marker=m.group(1)
card=('<a class="card" href="%s/">\n'
      '      <span class="tag" data-en="%s" data-ar="%s">%s</span>\n'
      '      <h3 data-en="%s" data-ar="%s">%s</h3>\n'
      '      <p data-en="%s" data-ar="%s">%s</p>\n'
      '    </a>\n    ' % (slug, tag, tag_ar, tag, title, title_ar, title, desc, desc_ar, desc))
assert marker in s, 'hub index marker not found'
if 'href="%s/"' % slug in s:
    print('card already present for', slug, '- left the existing one alone')
else:
    s=s.replace(marker, marker+card+'\n    ', 1)
    open(p,'w',encoding='utf-8').write(s)
    print('card added for', slug)
PY

echo "== 4. regenerate sitemap.xml (English and Arabic, with alternates)"
python3 - <<'PY2'
import os, datetime
base='https://ehabgmagency-del.github.io/projects/'
today=datetime.date.today().isoformat()
urls=[(base,'1.0',None)]
for d in sorted(os.listdir('.')):
    if os.path.isdir(d) and os.path.exists(os.path.join(d,'index.html')):
        en=base+d+'/'; ar=base+d+'/ar/'
        if os.path.exists(os.path.join(d,'ar','index.html')):
            urls.append((en,'0.9',(en,ar)))
            urls.append((ar,'0.9',(en,ar)))
        else:
            urls.append((en,'0.8',None))
out=['<?xml version="1.0" encoding="UTF-8"?>',
     '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
for u,pr,alt in urls:
    if alt:
        en,ar=alt
        out.append('  <url><loc>%s</loc><lastmod>%s</lastmod><priority>%s</priority>'
                   '<xhtml:link rel="alternate" hreflang="en" href="%s"/>'
                   '<xhtml:link rel="alternate" hreflang="ar" href="%s"/>'
                   '<xhtml:link rel="alternate" hreflang="x-default" href="%s"/></url>' % (u,today,pr,en,ar,en))
    else:
        out.append('  <url><loc>%s</loc><lastmod>%s</lastmod><priority>%s</priority></url>' % (u,today,pr))
out.append('</urlset>')
open('sitemap.xml','w',encoding='utf-8').write('\n'.join(out)+'\n')
print('sitemap:', len(urls), 'urls')
PY2

echo "== 4. commit and push"
git config user.email "ehabgm2000@gmail.com"; git config user.name "EhabGM"
git add -A
git -c user.email=ehabgm2000@gmail.com -c user.name=EhabGM commit -qm "Add $SLUG" || echo "nothing to commit"
printf 'https://x-access-token:%s@github.com\n' "$TOKEN" > /tmp/.gitcred; chmod 600 /tmp/.gitcred
git -c credential.helper="store --file=/tmp/.gitcred" push -q origin main
echo "pushed: $(git rev-parse --short HEAD)"
echo "== 5. live url: https://$OWNER.github.io/$REPO/$SLUG/"
