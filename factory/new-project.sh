#!/usr/bin/env bash
# Scaffold a new standalone project from the shared template.
# usage: ./factory/new-project.sh <slug> "<Title EN>" "<Title AR>" "<description EN>" "<description AR>"
set -euo pipefail
SLUG="${1:?usage: new-project.sh <slug> \"<Title>\" \"<Title AR>\" \"<desc>\" \"<desc AR>\"}"
TITLE="${2:-$SLUG}"; TITLE_AR="${3:-$TITLE}"; DESC="${4:-A free tool by EhabGM.}"; DESC_AR="${5:-$DESC}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DEST="$ROOT/$SLUG"
[ -e "$DEST" ] && { echo "already exists: $DEST" >&2; exit 1; }
mkdir -p "$DEST"
cp "$ROOT/_shared/style.css" "$ROOT/_shared/i18n.js" "$DEST/"
sed -e "s|__SLUG__|$SLUG|g" -e "s|__TITLE_AR__|$TITLE_AR|g" -e "s|__TITLE__|$TITLE|g" \
    -e "s|__DESC_AR__|$DESC_AR|g" -e "s|__DESC__|$DESC|g" \
    -e "s|__EXPLAIN_H2_AR__|How it works|g" -e "s|__EXPLAIN_H2__|How it works|g" \
    -e "s|__EXPLAIN_AR__|Write the principle behind the tool here.|g" \
    -e "s|__EXPLAIN__|Write the principle behind the tool here.|g" \
    "$ROOT/_template/index.html" > "$DEST/index.html"
echo "scaffolded $DEST"
