#!/usr/bin/env bash
# Takes the pictures in docs/ inside a clean container, so nothing personal can be in them.
# Usage: tests/screenshots.sh [folder]     (needs podman and ImageMagick; the first run installs everything)
set -euo pipefail
here=$(cd "$(dirname "$0")/.." && pwd); out=${1:-$here/docs}; n=nodots-shots; home=/home/nodots
if ! podman container exists $n; then
    podman run -d --name $n --hostname nodots --init --security-opt label=disable --cap-add SYS_NICE -v "$here:/repo:ro" docker.io/library/archlinux sleep infinity >/dev/null
    podman exec $n sh -c "pacman -Syu --noconfirm sudo; useradd -m nodots; echo 'nodots ALL=(ALL) NOPASSWD: ALL' >/etc/sudoers.d/n"
    podman exec -u nodots -e HOME=$home -w $home $n /repo/install.sh --yes
    podman exec $n pacman -S --needed --noconfirm python-dbusmock pipewire pipewire-pulse wireplumber
fi
podman restart -t 0 $n >/dev/null
podman exec $n sh -c 'for b in sway btop; do setcap -r "$(command -v $b)" 2>/dev/null; done
    rm -rf /run/user/1000 /tmp/shots /run/dbus/pid; mkdir -p /run/dbus /run/user/1000 /tmp/shots; chown nodots /run/user/1000 /tmp/shots; chmod 700 /run/user/1000; dbus-daemon --system --fork'
podman exec -d $n sh -c 'python3 /repo/tests/screenshots-mock.py >/tmp/mock.log 2>&1'
podman exec -u nodots -e HOME=$home -e USER=nodots -w $home $n timeout 230 bash /repo/tests/screenshots-session.sh
t=$(mktemp -d); trap 'rm -rf "$t"' EXIT; podman cp $n:/tmp/shots/. "$t"; mkdir -p "$out"
for f in "$t"/*.png; do b=$(basename "$f" .png)
    case $b in   # cut the small things out, so they can be read
        panel-*|notification|osd-silenced) crop=(-gravity northeast -crop 760x640+0+0 +repage) ;;
        dock) crop=(-gravity south -crop 760x240+0+0 +repage) ;;
        osd-volume) crop=(-gravity south -crop 1100x480+0+0 +repage) ;;
        menu-keybindings) crop=(-gravity center -crop 1100x1000+0+0 +repage) ;;
        menu-*|clipboard|scale|reminder) crop=(-gravity center -crop 1100x720+0+0 +repage) ;;
        *) crop=() ;; esac
    magick "$f" "${crop[@]}" -strip -quality 90 "$out/$b.jpg"
done
ls "$out"
