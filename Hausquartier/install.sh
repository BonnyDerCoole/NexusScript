#!/bin/sh
set -e
DIR="$(cd "$(dirname "$0")" && pwd)"
TARGET="$HOME/.local/bin/nexuscript"
mkdir -p "$HOME/.local/bin"
cp "$DIR/bin/NexusScript" "$TARGET"
chmod +x "$TARGET"
echo "Installiert: $TARGET"
echo "Starten mit: nexuscript"
echo "Falls 'nexuscript' nicht gefunden wird, fuege ~/.local/bin zum PATH hinzu."
