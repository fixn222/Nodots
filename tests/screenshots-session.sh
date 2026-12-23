#!/usr/bin/env bash
# Runs inside the container made by screenshots.sh: opens each feature and takes a picture of it.
export XDG_RUNTIME_DIR=/run/user/1000 WLR_BACKENDS=headless WLR_LIBINPUT_NO_DEVICES=1 LANG=C.UTF-8
S=~/.config/sway; D=$S/bin/do; rm -rf ~/.local/state/sway ~/.cache/cliphist ~/Projects
cp -r /repo/config/sway/. $S/; echo 'output HEADLESS-1 resolution 1920x1080' >$S/local.conf
mkdir -p ~/.config/fish/conf.d ~/.config/btop ~/Projects/{my-3d-app,portfolio,weather-api}
echo 'function fish_greeting; end' >~/.config/fish/conf.d/zz-quiet.fish; sed -i '/^function fish_greeting/,/^end/d' ~/.config/fish/config.fish
printf 'color_theme = "tokyo-night"\ntheme_background = False\nshown_boxes = "cpu mem proc"\n' >~/.config/btop/btop.conf   # no network box: it shows the IP address
# There is no mouse here, so this stands in for dragging a rectangle.
mkdir -p ~/fake; printf '#!/bin/sh\ncat ~/fake/area\n' >~/fake/slurp; chmod +x ~/fake/slurp; export PATH=~/fake:$PATH
if [ "${1:-}" != inside ]; then
    nodots --cpu >/tmp/sway.log 2>&1 &
    for _ in {1..40}; do sleep .25; SWAYSOCK=$(ls $XDG_RUNTIME_DIR/sway-ipc.* 2>/dev/null) && break; done
    export SWAYSOCK; sleep 3; swaymsg -q exec "sh -c 'bash $0 inside >/tmp/inside.log 2>&1; echo done >>/tmp/inside.log'"
    for _ in {1..300}; do sleep .5; tail -n1 /tmp/inside.log 2>/dev/null | grep -qx done && break; done
    swaymsg exit >/dev/null; cat /tmp/inside.log; exit
fi
pkill lxpolkit
(pipewire & sleep .5; wireplumber & pipewire-pulse &) >/dev/null 2>&1; sleep 2
pactl load-module module-null-sink sink_name=speakers sink_properties=device.description=Speakers
pactl load-module module-null-sink sink_name=headphones sink_properties=device.description=Headphones
pactl set-default-sink speakers; pactl set-sink-volume speakers 65%
pacat --client-name=Music --property=application.name=Music --property=media.name=Music /dev/zero & 
pic()   { grim "/tmp/shots/$1.png" && echo "$1"; }
quiet() { makoctl dismiss --all; sleep .4; }
menu()  { "$@" >/dev/null 2>&1 & sleep 1.8; }                 # open a fuzzel menu
shut()  { pkill -x fuzzel; sleep .4; }
panel() { $D panel "$1" >/tmp/panel-$1.log 2>&1 & sleep "${2:-2.5}"; pic "panel-$1"; pkill -f bin/panel; sleep .5; }
wall()  { echo "$S/backgrounds/$1.png" >~/.local/state/sway/wallpaper; $D wallpaper restore; sleep 1.5; }
T="foot -c $S/foot.ini"; I=~/.local/share/icons/TokyoNight-Sway/scalable/apps/tn

wall 0-aurora; pic wallpaper-aurora; wall 1-dusk; pic wallpaper-dusk; wall 2-nebula; pic wallpaper-nebula; wall 3-hills; pic wallpaper-hills; wall 4-night; pic wallpaper-night
wall 0-aurora
menu $D menu; pic menu-main; shut
for m in appearance capture toggle hardware system; do menu $D menu $m; pic menu-$m; shut; done
menu $D keys; pic menu-keybindings; shut
menu $D agents; pic menu-agents; shut
menu $D scale-menu; pic scale; shut
menu $D power; pic menu-power-profile; shut
menu $D remind; pic reminder; shut
for t in 'https://github.com/fixn222/Nodots' 'swaymsg reload' '#7aa2f7' 'Dotfiles for people with too many dots'; do printf %s "$t" | wl-copy; sleep .4; done
menu $D clipboard; pic clipboard; shut
$D apps >/dev/null 2>&1 & sleep 3; pic app-drawer; pkill -f bin/drawer; sleep .5

panel wifi 3; panel bluetooth; panel volume
notify-send -a Calendar -i "$I-time.svg" 'Stand-up in 10 minutes' 'Room 2, or join from your desk'; notify-send -a Music -i "$I-media.svg" 'Now playing' 'City Lights'; notify-send -a sway -i "$I-shot.svg" 'Screenshot saved and copied' '~/Pictures/Screenshots'
sleep .8; pic notification; quiet; panel notifications
$D osd volume raise; sleep .5; pic osd-volume; sleep 2; $D dnd; sleep .6; pic osd-silenced; sleep 2; $D dnd; quiet

$T nvim -R $S/waybar.css & sleep 1.5; $T -T btop -o locked-title=yes btop & sleep 2; swaymsg -q focus left; sleep .5; $T sh -c "cd $S; eza --icons --tree --level=2 -I 'agents|bin|__pycache__'; sleep 90" & sleep 3
pic desktop
echo '10,50 940x500' >~/fake/area; $D ocr; sleep 2.5; pic copy-text-from-screen; quiet
echo '53,31 1x1' >~/fake/area; $D color; sleep 1; pic color-picker; quiet
echo '10,50 940x500' >~/fake/area; $D shot; sleep 1; pic screenshot-tool; quiet
$D record & sleep 1; pic screen-recording; sleep 4; $D record; quiet
$D console >/dev/null 2>&1; sleep 2; pic drop-down-terminal; swaymsg -q '[app_id="^sway-console$"] kill'; sleep .6
$D pop; sleep .8; pic floating-window; $D pop; sleep .5
$D theme >/dev/null 2>&1 & sleep 3; pic theme-builder; pkill -f bin/theme-builder; sleep 1.5
nautilus --new-window $S/backgrounds >/dev/null 2>&1 & sleep 4
run()   { swaymsg -q -t send_tick "layout run $1"; sleep .5; }
$D layout scroll; sleep 2; run 'layout toggle splith splitv tabbed'; run 'focus left'; quiet; pic layout-scrolling
$D layout float; sleep 3
box()   { swaymsg -q "[$1] focus; [$1] resize set width $4 px height $5 px; [$1] move absolute position $2 px $3 px"; }
for t in $(swaymsg -t get_tree | jq '[..|objects|select(.pid and .app_id=="foot" and .name!="btop")|.id][]'); do swaymsg -q -t send_tick "layout min $t"; sleep .4; done
box 'app_id="^org.gnome.Nautilus$"' 60 100 960 600; box 'app_id="^foot$" title="btop"' 900 330 960 620; sleep 1.5; quiet; pic layout-floating
swaymsg -q -t send_tick "layout min $(swaymsg -t get_tree | jq '[..|objects|select(.pid and .app_id=="org.gnome.Nautilus")][0].id')"; sleep 1; pic dock
$D layout tile; sleep 1; quiet
swaymsg -q '[all] kill'; sleep .5
$D lock; sleep 2; pic lock-screen
