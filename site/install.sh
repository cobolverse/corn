#!/bin/sh
# SPDX-License-Identifier: MIT
# Install corn, the one COBOL command: https://cobolverse.github.io/corn/
#
#   curl -fsSL https://cobolverse.github.io/corn/install.sh | sh
#
# It copies one file, corn.py, to ~/.local/bin/corn. It never uses sudo and
# changes nothing else. Set CORN_BIN to install somewhere else.
set -eu

main() {
  url="${CORN_URL:-https://cobolverse.github.io/corn/corn.py}"
  bin="${CORN_BIN:-$HOME/.local/bin}"

  python3 -c 'import sys; sys.exit(sys.version_info < (3, 11))' 2>/dev/null || {
    echo "corn needs Python 3.11 or newer; python3 here is" \
      "$(python3 --version 2>/dev/null || echo missing)." >&2
    exit 1
  }

  mkdir -p "$bin"
  tmp=$(mktemp "$bin/.corn.XXXXXX")
  trap 'rm -f "$tmp"' EXIT
  if command -v curl >/dev/null; then
    curl -fsSL "$url" -o "$tmp"
  else
    wget -qO "$tmp" "$url"
  fi
  # A cut-off download or an error page never becomes a command.
  version=$(python3 "$tmp" --version 2>/dev/null) || version=
  case "$version" in
    "corn "*) ;;
    *) echo "$url did not give a working corn.py" >&2; exit 1 ;;
  esac
  chmod 755 "$tmp"
  mv "$tmp" "$bin/corn"
  echo "Installed $version in $bin/corn"

  case ":$PATH:" in
    *":$bin:"*) ;;
    *) echo "Put it on your PATH: export PATH=\"$bin:\$PATH\"" ;;
  esac
  echo "Next: corn setup --system installs GnuCOBOL and Rust, then every tool."
}

main
