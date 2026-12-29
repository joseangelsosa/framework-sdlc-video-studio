#!/bin/zsh
cd "${0:A:h}" || exit 1
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
if command -v python3.11 >/dev/null; then
  python3.11 tools/install.py --system
elif command -v python3.12 >/dev/null; then
  python3.12 tools/install.py --system
else
  echo "Instala Python 3.11 o 3.12 según README.md."
  exit 1
fi
