#!/usr/bin/env bash
# Installs this Sway desktop on Arch, Debian, Ubuntu, Fedora, openSUSE, Void and distros based on them.
set -euo pipefail
usage() { cat <<'U'
Usage: ./install.sh [options]      (as your normal user, not root)
  --dry-run      show what would happen and change nothing
  --yes          do not ask questions
  --minimal      only the needed packages, no extra apps
  --no-packages  do not install packages
  --no-system    do not add the login entries (needs no root with --no-packages)
  --no-downloads do not download the font, cursor and GTK theme
Files that would be replaced are first moved to ~/.config-backup-<date>.
U
}
dry= yes= minimal= packages=1 system=1 downloads=1
for a; do case $a in
    --dry-run) dry=1 ;; --yes|-y) yes=1 ;; --minimal) minimal=1 ;; --no-packages) packages= ;; --no-system) system= ;; --no-downloads) downloads= ;;
    -h|--help) usage; exit ;; *) usage >&2; exit 2 ;; esac; done

here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
conf=${XDG_CONFIG_HOME:-$HOME/.config}; data=$HOME/.local/share; backup=$HOME/.config-backup-$(date +%Y%m%d-%H%M%S); warnings=()
step() { printf '\n\e[1;34m==>\e[0m \e[1m%s\e[0m\n' "$*"; }
warn() { printf '\e[33m  ! %s\e[0m\n' "$*"; warnings+=("$*"); }
die()  { printf '\e[31mError: %s\e[0m\n' "$*" >&2; exit 1; }
run()  { if [ -n "$dry" ]; then printf '  would run:'; printf ' %q' "$@"; echo; else "$@"; fi; }
[ "$(id -u)" -ne 0 ] || die "Run this as your normal user. It asks for root rights when it needs them."
[ "$conf" = "$HOME/.config" ] || die "The scripts expect settings in ~/.config, but XDG_CONFIG_HOME is $conf."

again() { # downloads can stall on a busy mirror: try up to three times, keeping what already arrived
    local n; for n in 1 2 3; do run "$@" && return; [ "$n" = 3 ] || { echo "  That failed; trying again."; sleep 3; }; done
    die "The package manager failed three times. Look at its message above; running this script again continues where it stopped."
}

family() {
    local ID= ID_LIKE=; . /etc/os-release
    for i in $ID $ID_LIKE; do case $i in
        arch|archlinux|manjaro|endeavouros|cachyos|artix) echo arch; return ;; debian|ubuntu|linuxmint|pop|raspbian) echo debian; return ;;
        fedora|nobara) echo fedora; return ;; opensuse*|suse) echo suse; return ;; void) echo void; return ;; nixos|alpine|gentoo) break ;; esac; done
}
root=()
if [ -n "$packages$system" ]; then
    if command -v sudo >/dev/null; then root=(sudo); elif command -v doas >/dev/null; then root=(doas)
    elif [ -z "$dry" ]; then die "Install and set up sudo or doas first (or use --no-packages --no-system)."; else root=(sudo); fi
fi
fam=$(family)
if [ -n "$packages" ] && [ -z "$fam" ]; then
    die "No package list for this distro. Install the programs in packages/ yourself, then run: ./install.sh --no-packages"
fi
if [ -d /run/ostree-booted ] || [ -e /run/ostree-booted ]; then
    [ -z "$packages" ] || die "This is an image-based system (such as Silverblue). Layer the packages in packages/fedora with rpm-ostree, reboot, then run: ./install.sh --no-packages"
fi

step "Nodots on ${fam:-an unknown distro}"
echo "  Settings go to ~/.config; replaced files are kept in ${backup/#$HOME/\~}."
[ "$fam" = arch ] && [ -n "$packages" ] && echo "  Arch does not support partial upgrades, so this also updates your whole system."
if [ -z "$yes$dry" ]; then read -rp "  Continue? [y/N] " a; [[ $a == [yY]* ]] || exit 0; fi

if [ -n "$packages" ]; then
    step "Packages"
    need=(); opt=()
    while read -r p; do case $p in ''|'#'*) ;; '?'*) [ -n "$minimal" ] || opt+=("${p#\?}") ;; *) need+=("$p") ;; esac; done <"$here/packages/$fam"
    all=("${need[@]}" "${opt[@]}"); have=()
    # Most package managers stop at an unknown name, so leave those out first; dnf can skip them itself.
    known() { case $fam in
        arch) pacman -Si "$1" ;; debian) LC_ALL=C apt-cache policy "$1" | grep 'Candidate: [^(]' ;; void) xbps-query -R "$1" ;; esac >/dev/null 2>&1; }
    keep() { for p in "${all[@]}"; do if known "$p"; then have+=("$p"); else warn "not in this distro: $p"; fi; done; }
    case $fam in
    arch)   again "${root[@]}" pacman -Syu --noconfirm; [ -n "$dry" ] && have=("${all[@]}") || keep
            again "${root[@]}" pacman -S --needed --noconfirm "${have[@]}" ;;
    debian) again "${root[@]}" apt-get update; [ -n "$dry" ] && have=("${all[@]}") || keep
            again "${root[@]}" env DEBIAN_FRONTEND=noninteractive apt-get install -y "${have[@]}" ;;
    fedora) again "${root[@]}" dnf install -y --skip-unavailable "${all[@]}" ;;
    suse)   again "${root[@]}" zypper --non-interactive refresh
            unknown=" $("${root[@]}" env LC_ALL=C zypper --no-refresh --non-interactive install --dry-run "${all[@]}" 2>&1 | sed -n "s/^No provider of '\(.*\)' found.*/\1/p" | tr '\n' ' ' || true)"
            for p in "${all[@]}"; do if [[ $unknown == *" $p "* ]]; then warn "not in this distro: $p"; else have+=("$p"); fi; done
            again "${root[@]}" zypper --non-interactive install "${have[@]}" ;;
    void)   again "${root[@]}" xbps-install -Syu xbps; again "${root[@]}" xbps-install -yu; [ -n "$dry" ] && have=("${all[@]}") || keep
            again "${root[@]}" xbps-install -y "${have[@]}" ;;
    esac
fi

step "Settings"
put() { # put <file or folder in the repo> <destination>
    if [ -e "$2" ] || [ -L "$2" ]; then
        diff -rq "$1" "$2" >/dev/null 2>&1 && return
        run mkdir -p "$backup/$(dirname "${2#"$HOME"/}")"; run mv "$2" "$backup/${2#"$HOME"/}"
    fi
    run mkdir -p "$(dirname "$2")"; run cp -R "$1" "$2"
}
keep_local=; [ -f "$conf/sway/local.conf" ] && keep_local=$(cat "$conf/sway/local.conf")
if [ -d "$conf/sway" ] && ! diff -rq -x local.conf -x __pycache__ "$here/config/sway" "$conf/sway" >/dev/null 2>&1 || [ ! -d "$conf/sway" ]; then put "$here/config/sway" "$conf/sway"; fi
if [ -z "$dry" ] && [ ! -f "$conf/sway/local.conf" ]; then
    printf '%s\n' "${keep_local:-# Settings for this computer only, for example:
# output eDP-1 scale 1.25
# input type:keyboard xkb_layout de}" >"$conf/sway/local.conf"
fi
for f in foot/foot.ini mako/config fish/config.fish fish/conf.d/tokyonight.fish fish/functions/y.fish fish/functions/theme.fish \
    gtk-3.0/gtk.css gtk-3.0/settings.ini gtk-4.0/gtk.css gtk-4.0/settings.ini starship.toml; do put "$here/config/$f" "$conf/$f"; done
# foot renamed its colour settings and refuses to start with names it does not know; older versions need the old ones.
foot_ini=$conf/foot/foot.ini
if [ -z "$dry" ] && command -v foot >/dev/null && ! foot --check-config -c "$foot_ini" >/dev/null 2>&1; then
    cp "$foot_ini" "$foot_ini.new"
    if foot --check-config -c "$foot_ini" 2>&1 | grep -q resize-by-cells; then sed -i '/^resize-by-cells=/d' "$foot_ini"; fi
    sed -i 's/^\[colors-dark\]/[colors]/' "$foot_ini"
    foot --check-config -c "$foot_ini" >/dev/null 2>&1 || sed -i -e 's/^cursor=/color=/' -e 's/^\[colors\]/[cursor]/' -e '/^color=/a [colors]' "$foot_ini"
    if foot --check-config -c "$foot_ini" >/dev/null 2>&1; then echo "  Terminal colours: using the names your foot version knows"
    else mv "$foot_ini.new" "$foot_ini"; warn "foot does not accept $foot_ini; run: foot --check-config"; fi
    rm -f "$foot_ini.new"
fi
put "$here/icons/TokyoNight-Sway" "$data/icons/TokyoNight-Sway"
[ -z "$dry" ] && mkdir -p "$HOME/Pictures/Wallpapers"
# Put your theme back on the new files.
if [ -z "$dry" ] && [ -f "${XDG_STATE_HOME:-$HOME/.local/state}/sway/theme/current.json" ]; then /usr/bin/python3 "$conf/sway/bin/theming.py" reapply || warn "could not put your theme back; run: ~/.config/sway/bin/do theme reapply"; fi

if [ -n "$downloads" ]; then
    step "Font, cursor and GTK theme"
    fetch() { # fetch <address> <sha256> <folder>
        if [ -n "$dry" ]; then echo "  would download: $1"; return; fi
        local t; t=$(mktemp)
        if curl -fsSL --retry 3 -o "$t" "$1" && echo "$2  $t" | sha256sum -c --quiet; then mkdir -p "$3" && tar -xJf "$t" -C "$3"
        else warn "download failed or did not match its checksum: $1"; fi
        rm -f "$t"
    }
    gh=https://github.com
    if fc-list 2>/dev/null | grep -q 'JetBrainsMono Nerd Font'; then echo "  Font: already there"
    else fetch $gh/ryanoasis/nerd-fonts/releases/download/v3.5.1/JetBrainsMono.tar.xz 04d5e8f903693f9dd13e16f867e994834e681eb3c72c0d337a770dcda09010cf "$data/fonts/JetBrainsMonoNerd"
        [ -n "$dry" ] || fc-cache -f "$data/fonts" || true; fi
    if [ -d /usr/share/icons/Bibata-Modern-Classic ] || [ -d "$data/icons/Bibata-Modern-Classic" ]; then echo "  Cursor: already there"
    else fetch $gh/ful1e5/Bibata_Cursor/releases/download/v2.0.7/Bibata-Modern-Classic.tar.xz 7d3495864e5bbef02f5e77de760b2905903b63c71495a78ef6306d19a3b556d8 "$data/icons"; fi
    if [ -d /usr/share/themes/adw-gtk3-dark ] || [ -d "$data/themes/adw-gtk3-dark" ]; then echo "  GTK theme: already there"
    else fetch $gh/lassekongo83/adw-gtk3/releases/download/v6.5/adw-gtk3v6.5.tar.xz a81780fadfc432be0fc3d89c4ebb41aa28e4f032d42c36f9789c57dd10cfa41c "$data/themes"; fi
fi

if [ -n "$system" ]; then
    step "Login entries"
    run "${root[@]}" install -Dm755 "$here/system/nodots" /usr/local/bin/nodots
    for f in nodots nodots-cpu; do run "${root[@]}" install -Dm644 "$here/system/$f.desktop" "/usr/share/wayland-sessions/$f.desktop"; done
fi

if [ -z "$dry" ]; then
    step "Check"
    missing=()
    for c in sway swaybg swaylock swayidle waybar mako makoctl fuzzel foot fish wl-copy cliphist grim slurp jq notify-send playerctl brightnessctl nmcli bluetoothctl wpctl pactl; do
        command -v "$c" >/dev/null || missing+=("$c"); done
    command -v magick >/dev/null || command -v convert >/dev/null || missing+=(ImageMagick)
    /usr/bin/python3 -c 'import gi, cairo, i3ipc
for n, v in (("Gtk","3.0"),("GtkLayerShell","0.1"),("NM","1.0")): gi.require_version(n, v)' 2>/dev/null || missing+=("Python modules (gi, cairo, i3ipc, GtkLayerShell, NM)")
    if [ ${#missing[@]} -gt 0 ]; then
        printf '\e[31m  Missing: %s\e[0m\n' "${missing[@]}"; echo "  The settings are in place, but install these before logging in."; exit 1
    fi
    echo "  Everything that is needed is installed."
fi
[ ${#warnings[@]} -eq 0 ] || { step "Notes"; printf '  - %s\n' "${warnings[@]}"; }
[ -d "$backup" ] && echo "  Your earlier files: $backup"
step "Done"
echo "  Log out and choose \"Nodots\". If you see dots or broken pixels, choose \"Nodots (CPU)\"."
echo "  Without a login screen, run: nodots      Super+K shows every shortcut."
