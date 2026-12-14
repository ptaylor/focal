#!/usr/bin/env bash
# Link the Focal CLI into $HOME/bin. Safe to run repeatedly.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET="$SCRIPT_DIR/focal.py"
BIN_DIR="$HOME/bin"
LINK="$BIN_DIR/focal"

if [ ! -f "$TARGET" ]; then
  echo "Could not find focal.py next to install.sh (looked in $SCRIPT_DIR)." >&2
  exit 1
fi

chmod +x "$TARGET" 2>/dev/null || true
mkdir -p "$BIN_DIR"

if [ -L "$LINK" ] && [ "$(readlink "$LINK")" = "$TARGET" ]; then
  echo "Already installed: $LINK -> $TARGET"
elif [ -e "$LINK" ] && [ ! -L "$LINK" ]; then
  echo "Refusing to overwrite existing non-symlink $LINK. Move it away and run install.sh again." >&2
  exit 1
else
  ln -sfn "$TARGET" "$LINK"
  echo "Installed: $LINK -> $TARGET"
fi

# Warn when $HOME/bin is not on PATH. zsh is the default shell on macOS.
case ":$PATH:" in
  *":$BIN_DIR:"*) ;;
  *)
    cat >&2 <<'WARN'
Warning: $HOME/bin is not on your PATH, so typing `focal` will not work yet.

Add this line to your zsh configuration (~/.zshrc):

  export PATH="$HOME/bin:$PATH"

Then apply it with:  source ~/.zshrc
WARN
    ;;
esac

cat <<'USAGE'
Run the web app:   focal
Command-line:      focal Gaeilge --dialect munster
USAGE
