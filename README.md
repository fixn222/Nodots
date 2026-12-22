# Nodots

**Dotfiles for people with too many dots.**

My graphics card broke and started filling the screen with dots. So I built a desktop that can draw everything on the CPU: no GPU, no dots. Then I made it look good.

It is a see-through Tokyo Night setup for [Sway](https://swaywm.org) with Omarchy-style shortcuts, its own menus and dropdown panels, and an install script for the main Linux families. It works on healthy graphics cards too.

![Desktop](docs/desktop.jpg)

| | |
|---|---|
| ![App drawer](docs/app-drawer.jpg) | ![Main menu](docs/menu-main.jpg) |
| ![Wi-Fi panel](docs/panel-wifi.jpg) | ![Volume panel](docs/panel-volume.jpg) |

**[See every feature with pictures](docs/README.md)**

## Install

```sh
git clone https://github.com/fixn222/Nodots.git nodots
cd nodots
./install.sh --dry-run   # look first; changes nothing
./install.sh
```

Then log out and choose **Nodots**. If you see dots or broken pixels, choose **Nodots (CPU)**, which draws without the graphics card.

Run it as your normal user. Files it replaces are moved to `~/.config-backup-<date>` first. `./install.sh --help` lists the options.

| Family | Also covers | Tested on |
|---|---|---|
| Arch | EndeavourOS, CachyOS, Manjaro | Arch |
| Fedora | Nobara | Fedora 45 |
| Debian | Ubuntu, Mint, Pop!_OS | Debian 13, Ubuntu 26.04 |
| openSUSE | | Tumbleweed |
| Void | | glibc |

The tests install everything in a container and start Sway on a virtual screen. They do not cover real graphics cards, Wi-Fi, Bluetooth, sound or login screens. Distros in the middle column use the same packages but were not tested.

**Other distros:** install the programs listed in `packages/` yourself, then run `./install.sh --no-packages`. This is also the way for image-based systems such as Silverblue. NixOS is not supported, because the scripts expect `/usr/bin/python3`.

- **Arch:** the installer updates the whole system, because Arch does not support partial upgrades.
- **Wi-Fi panel:** needs the NetworkManager service. The installer does not switch it on, so that it cannot break the network setup you have. With systemd: `sudo systemctl enable --now NetworkManager bluetooth`.
- **Void:** install `bash` and `git` first, and switch on the `dbus`, `elogind`, `NetworkManager` and `bluetoothd` services yourself.

## Main shortcuts

| Keys | Action |
|---|---|
| Super+K | Search every shortcut |
| Super+Space | Main menu and apps |
| Super+Return | Terminal |
| Super+Shift+Return | Browser |
| Super+W | Close window |
| Super+1 … 0 | Workspaces |
| Super+Ctrl+Space | Next wallpaper |
| Print | Screenshot |
| Super+Escape | Lock, log out, shut down |

## Make it yours

- `~/.config/sway/local.conf`: monitor, keyboard layout and other settings for one computer. The installer never replaces it.
- `~/Pictures/Wallpapers`: your own wallpapers.
- `SWAY_BROWSER`: set this variable to choose a browser. Otherwise the first one found is used (Brave, Chrome, Chromium, Vivaldi, Firefox).
- After changing settings, `./collect.sh` copies them back here so you can commit them.

## CPU mode and speed

See-through windows are slow to draw on the CPU. `extras/fast-blend/build.sh` builds a helper that fixes this. It was written for wlroots 0.18 (Debian 13) and has not been run on newer versions. Arch and Fedora also give Sway a special permission (`cap_sys_nice`) that stops helpers like this from loading, so expect CPU mode to be slower there. Making windows solid helps: set `alpha=1` in `~/.config/foot/foot.ini`.

## Tests

```sh
tests/containers.sh install   # needs podman; add distro names to pick some
tests/containers.sh run
tests/containers.sh clean
```

## Credits

- Colours: [Tokyo Night](https://github.com/folke/tokyonight.nvim). Shortcuts: modelled on [Omarchy](https://omarchy.org).
- Menu icons: drawn from [Nerd Fonts](https://www.nerdfonts.com) Material Design glyphs with `extras/art/make-icons.py`.
- Downloaded at install where the distro lacks them: JetBrainsMono Nerd Font, [Bibata](https://github.com/ful1e5/Bibata_Cursor) and [adw-gtk3](https://github.com/lassekongo83/adw-gtk3).

## License

[MIT](LICENSE). The Tokyo Night fish colours and the Material Design glyphs in the menu icons come from the projects credited above and keep their own licenses.
