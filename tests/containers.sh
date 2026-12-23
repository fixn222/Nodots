#!/usr/bin/env bash
# Installs the desktop in throwaway podman containers and starts it there without a screen.
# Usage: tests/containers.sh install|resume|run|clean [distro...]      Logs and screenshots: $OUT (default /tmp/sway-tests)
set -uo pipefail
here=$(cd "$(dirname "$0")/.." && pwd); OUT=${OUT:-/tmp/sway-tests}; mkdir -p "$OUT"
declare -A image=([arch]=docker.io/library/archlinux [debian]=docker.io/library/debian:trixie [ubuntu]=docker.io/library/ubuntu:latest
  [fedora]=registry.fedoraproject.org/fedora:latest [suse]=docker.io/opensuse/tumbleweed:latest [void]=ghcr.io/void-linux/void-glibc-full:latest)
declare -A prep=([arch]='pacman -Syu --noconfirm sudo' [debian]='apt-get update && apt-get install -y sudo' [ubuntu]='apt-get update && apt-get install -y sudo'
  [fedora]='dnf install -y sudo dbus-daemon' [suse]='zypper -n install sudo dbus-1-daemon' [void]='xbps-install -Syu xbps; xbps-install -y sudo shadow bash')
do=${1:-}; shift; [ $# -gt 0 ] || set -- arch debian ubuntu fedora suse void
one() { local d=$1 n=sway-test-$1
    case $do in
    install) podman rm -f "$n" >/dev/null 2>&1
        podman run -d --name "$n" --security-opt label=disable --cap-add SYS_NICE -v "$here:/repo:ro" "${image[$d]}" sleep infinity >/dev/null &&
        podman exec "$n" sh -c "${prep[$d]}; useradd -m tester; mkdir -p /etc/sudoers.d; echo 'tester ALL=(ALL) NOPASSWD: ALL' >/etc/sudoers.d/tester" &&
        podman exec -u tester -e HOME=/home/tester -w /home/tester "$n" /repo/install.sh --yes ;;
    resume) podman exec -u tester -e HOME=/home/tester -w /home/tester "$n" /repo/install.sh --yes ;;
    run) podman restart -t 0 "$n" >/dev/null; rm -rf "${OUT:?}/$d"   # nothing left over from an earlier run
        # a system message bus, which waybar needs; and no file capability, which a container may refuse to grant
        podman exec "$n" sh -c 'command -v setcap >/dev/null && setcap -r "$(command -v sway)" 2>/dev/null; rm -rf /run/user/1000 /tmp/shots /run/dbus/pid; mkdir -p /run/dbus; dbus-daemon --system --fork; mkdir -p /run/user/1000 && chown tester /run/user/1000 && chmod 700 /run/user/1000'
        podman exec -u tester -e HOME=/home/tester -e USER=tester -e XDG_RUNTIME_DIR=/run/user/1000 -w /home/tester "$n" timeout 90 bash /repo/tests/session.sh; r=$?
        podman cp "$n:/tmp/shots" "$OUT/$d" >/dev/null 2>&1; return $r ;;
    clean) podman rm -f "$n" ;;
    *) sed -n 2,3p "$0"; return 2 ;; esac; }
fail=0; declare -A pid
for d; do one "$d" >"$OUT/$d-$do.log" 2>&1 & pid[$d]=$!; done
for d; do if wait "${pid[$d]}"; then echo "ok    $d"; else echo "FAIL  $d  ($OUT/$d-$do.log)"; fail=1; fi; done
exit $fail
