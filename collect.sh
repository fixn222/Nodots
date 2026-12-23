#!/usr/bin/env bash
# Copies your current settings back into this repo, so you can look at "git diff" and commit them.
set -euo pipefail
cd "$(dirname "$0")"
[ -f ~/.config/sway/bin/session ] && grep -q 'local.conf' ~/.config/sway/config || { echo "Run install.sh on this computer first; these settings are not from this repo." >&2; exit 1; }
rm -rf config/sway; cp -R ~/.config/sway config/sway; rm -rf config/sway/bin/__pycache__ config/sway/local.conf
for f in $(git ls-files config | grep -v '^config/sway/' | grep -v '^config/mako/' | { grep -q '^\[colors\]' ~/.config/foot/foot.ini && grep -v '^config/foot/' || cat; }); do [ -f ~/."$f" ] && cp ~/."$f" "$f"; done
# With a theme on, the files above have its colours; take the clean copies instead.
base=${XDG_STATE_HOME:-$HOME/.local/state}/sway/theme/base
if [ -d "$base" ]; then
    /usr/bin/python3 ~/.config/sway/bin/theming.py sync
    for f in $(git ls-files config | grep -v '^config/mako/'); do b=$base/.$f; [ -f "$b" ] && { [ "$f" != config/foot/foot.ini ] || ! grep -q '^\[colors\]' "$b"; } && cp "$b" "$f"; done
fi
git status --short
