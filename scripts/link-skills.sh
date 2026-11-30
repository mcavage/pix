#!/bin/sh
# Symlink every skill in this repository into ~/.agents/skills (or TARGET_DIR),
# and prune dead links that used to point into this repository.
set -eu
ROOT=$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd)
TARGET="${1:-${HOME}/.agents/skills}"
mkdir -p "$TARGET"

# Prune stale symlinks that pointed into this repo's skills/
for link in "$TARGET"/*; do
  [ -L "$link" ] || continue
  dest=$(readlink "$link")
  case "$dest" in
    "$ROOT/skills/"*)
      if [ ! -f "$dest/SKILL.md" ]; then
        rm "$link"
        echo "removed stale link: ${link##*/}"
      fi
      ;;
  esac
done

linked=0
for skill in "$ROOT"/skills/*; do
  [ -f "$skill/SKILL.md" ] || continue
  name=${skill##*/}
  dest="$TARGET/$name"
  if [ -L "$dest" ] && [ "$(readlink "$dest")" = "$skill" ]; then
    continue
  fi
  if [ -e "$dest" ] && [ ! -L "$dest" ]; then
    echo "skip (real directory exists): $dest" >&2
    continue
  fi
  ln -sfn "$skill" "$dest"
  linked=$((linked + 1))
done
echo "linked $linked skill(s) from $ROOT/skills into $TARGET"
