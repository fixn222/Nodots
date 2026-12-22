#!/bin/bash
# Builds the CPU-mode speed-up and installs it to /usr/local/lib/nodots.
# Needs a C compiler, pkg-config and the wlroots development files that match your Sway.
set -euo pipefail
src=$(dirname "$(readlink -f "$0")"); t=$(mktemp -d); trap 'rm -rf "$t"' EXIT
so=$(ldd "$(command -v sway)" | grep -o 'libwlroots-[0-9.]*[0-9]\.so' | head -1); pc=${so#lib}; pc=${pc%.so}
[ -n "$pc" ] || { echo "Cannot tell which wlroots your Sway uses." >&2; exit 1; }
[ "$pc" = wlroots-0.18 ] || echo "Note: this was written for wlroots 0.18 and you have $pc. If Sway does not start, delete /usr/local/lib/nodots."
pkg-config --exists "$pc" || { echo "Install the development files for $pc first." >&2; exit 1; }
# shellcheck disable=SC2046
cc -O2 -Wall -shared -fPIC -DWLR_USE_UNSTABLE $(pkg-config --cflags "$pc" wayland-server pixman-1) "$src/fast-blend.c" -o "$t/fast-blend.so"
echo "$so" >"$t/fast-blend.so.wlroots"
[ "${1:-}" = --check ] && { echo "Builds with $pc."; exit; }
root=$(command -v sudo || command -v doas)
"$root" install -Dm755 "$t/fast-blend.so" /usr/local/lib/nodots/fast-blend.so
"$root" install -Dm644 "$t/fast-blend.so.wlroots" /usr/local/lib/nodots/fast-blend.so.wlroots
echo "Installed. Log out and pick \"Nodots (CPU)\"."
