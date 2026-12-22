#!/usr/bin/env bash
# Runs inside a test container: starts Sway on a virtual screen through the real launcher and tries the desktop.
S=~/.config/sway; mkdir -p /tmp/shots; bad=0
ok() { local n=$1; shift; if out=$("$@" 2>&1); then echo "ok    $n"; else echo "FAIL  $n: ${out:0:400}"; bad=1; fi; }
export LANG=C.UTF-8 WLR_BACKENDS=headless WLR_LIBINPUT_NO_DEVICES=1
sway --version; foot --version | head -1; waybar --version 2>/dev/null | head -1
ok "sway config"   env WLR_RENDERER=pixman sway --validate
ok "foot config"   foot --check-config -c $S/foot.ini
ok "fuzzel config" fuzzel --check-config --config $S/fuzzel.ini
ok "python files"  env PYTHONPYCACHEPREFIX=/tmp/pyc /usr/bin/python3 -m py_compile $S/bin/{panel,drawer,menu,agents,sendkey,fade-windows,autotile} $S/bin/{applist,motion}.py
ok "fish config"   sh -c 'e=$(fish -i -c exit 2>&1 >/dev/null | grep -iE "error|unknown|not found"); [ -z "$e" ] || { echo "$e"; exit 1; }'
/usr/local/bin/nodots --cpu >/tmp/shots/sway.log 2>&1 &
for _ in {1..40}; do sleep .25; SWAYSOCK=$(ls /run/user/1000/sway-ipc.* 2>/dev/null | head -1); [ -n "$SWAYSOCK" ] && break; done
export SWAYSOCK; sleep 4
WAYLAND_DISPLAY=$(cd /run/user/1000 && ls -d wayland-? | head -1); export WAYLAND_DISPLAY XDG_CURRENT_DESKTOP=sway SWAY_CPU=1
# the private message bus that the launcher started
DBUS_SESSION_BUS_ADDRESS=$(tr '\0' '\n' </proc/"$(pgrep -x sway | head -1)"/environ | sed -n 's/^DBUS_SESSION_BUS_ADDRESS=//p'); export DBUS_SESSION_BUS_ADDRESS
ok "sway answers"  swaymsg -t get_version
for p in waybar mako swaybg swayidle; do ok "$p runs" pgrep -x $p; done
ok "tiling helper" pgrep -f 'autotil'
ok "fade helper"   pgrep -f bin/fade-windows
swaymsg -q exec "$S/bin/do term" ; sleep 1.5; swaymsg -q exec "$S/bin/do term sh"; sleep 2
swaymsg -t get_tree | jq -r '..|objects|select(.pid)|"\(.app_id) \(.name)"' >/tmp/shots/windows.log
ok "two terminals" sh -c '[ "$(swaymsg -t get_tree | jq "[..|objects|select(.app_id==\"foot\")]|length")" = 2 ]'
ok "screenshot"    grim /tmp/shots/desktop.png
for v in notifications volume; do $S/bin/do panel $v >/tmp/shots/panel-$v.log 2>&1 & p=$!; sleep 2; ok "panel $v" kill -0 $p; grim /tmp/shots/panel-$v.png; kill $p; done
$S/bin/do menu >/tmp/shots/menu.log 2>&1 & sleep 2; ok "main menu" pgrep -x fuzzel; grim /tmp/shots/menu.png; pkill -x fuzzel; sleep .3
$S/bin/do apps >/tmp/shots/drawer.log 2>&1 & sleep 2.5; ok "app drawer" pgrep -f bin/drawer; grim /tmp/shots/drawer.png; pkill -f bin/drawer
ok "toggles"       sh -c "$S/bin/do dnd && $S/bin/do is dnd && $S/bin/do dnd"
echo hello | wl-copy; sleep .7; ok "clipboard history" sh -c 'cliphist list | grep -q hello'
ok "wallpaper"     $S/bin/do wallpaper next
ok "lock picture"  sh -c 'for i in 1 2 3 4 5 6; do [ -s ~/.local/state/sway/lock.png ] && exit 0; sleep 1; done; exit 1'
swaymsg exit >/dev/null 2>&1; sleep 1
grep -iE 'error|not found|deprecat|unknown' /tmp/shots/*.log | grep -viE 'dbus|bluez|rtkit|libinput|udev|logind|upower|portal' | cut -c1-220 | sort -u | head -15
exit $bad
