#!/usr/bin/env bash
# ساختِ EPUB از فصل‌ها · Build an EPUB from the Farsi chapters
# Usage (from the Studio folder):   bash tools/epub/build-epub.sh
# Optional: bash tools/epub/build-epub.sh babylon-539 12   (story, last chapter)
set -euo pipefail
cd "$(dirname "$0")/../.."                      # → Studio/
STORY="${1:-babylon-539}"
LAST="${2:-99}"
SRC="stories/$STORY/04-manuscript/fa"
OUT="stories/$STORY/04-manuscript/epub"
TOOLS="tools/epub"
mkdir -p "$OUT"

# only final chapters: ch01.md, ch02.md … (not -notes, -sources, -draft1)
FILES=()
for f in "$SRC"/ch[0-9][0-9].md; do
  n=$(basename "$f" .md); n=$((10#${n#ch}))
  [ "$n" -le "$LAST" ] && FILES+=("$f")
done
[ ${#FILES[@]} -eq 0 ] && { echo "No chapters found in $SRC"; exit 1; }

# give each chapter's footnotes unique labels ([^3] → [^c2-3]) so chapters don't clash
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
for f in "${FILES[@]}"; do
  n=$(basename "$f" .md); n=$((10#${n#ch}))
  sed -E "s/\[\^([0-9]+)\]/[^c${n}-\1]/g" "$f" > "$TMP/$(basename "$f")"
  printf '\n\n' >> "$TMP/$(basename "$f")"
done

NAME="hefdah-rooz-$(date +%Y%m%d).epub"
pandoc "$TMP"/ch*.md \
  --from markdown --to epub3 \
  --metadata-file="$TOOLS/metadata.yaml" \
  --css="$TOOLS/book.css" \
  --epub-embed-font="$TOOLS/fonts/Vazirmatn-FD-Regular.ttf" \
  --epub-embed-font="$TOOLS/fonts/Vazirmatn-FD-Bold.ttf" \
  --split-level=1 \
  --toc --toc-depth=2 \
  -o "$OUT/$NAME"

echo "✓ ${#FILES[@]} chapters → $OUT/$NAME"
