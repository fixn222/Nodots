# Nodots

**Dotfiles for people with too many dots.**

My graphics card broke and started filling the screen with dots. So I built a desktop that can draw everything on the CPU: no GPU, no dots. Then I made it look good.

It is a see-through Tokyo Night setup for [Sway](https://swaywm.org) with Omarchy-style shortcuts, its own menus and dropdown panels, and an install script for the main Linux families. It works on healthy graphics cards too.

![Desktop](docs/desktop.jpg)

| | |
|---|---|
| ![App drawer](docs/app-drawer.jpg) | ![Main menu](docs/menu-main.jpg) |
| ![Scrolling workspace](docs/layout-scrolling.jpg) | ![Floating workspace with a dock](docs/layout-floating.jpg) |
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

The tests install everything in a container and start Sway on a virtual screen. They do not cover real graphics cards, Wi-Fi, Bluetooth, sound or login screens. Distros in the middle column use the same packages but were not tested. The scrolling and floating workspaces were tested on Arch and Debian 13 only.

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
| Super+Shift+L | Change this workspace's layout |
| Super+Ctrl+Space | Next wallpaper |
| Super+Ctrl+Shift+Space | Choose a theme |
| Print | Screenshot |
| Super+Escape | Lock, log out, shut down |

## Layouts

Each workspace can arrange its windows in its own way. **Click the number of the workspace you are on** to go to the next layout; the icon beside the numbers shows which one is active (right-click it for a list). Each number keeps its layout, also after you log out.

| | Tiling | Scrolling, like niri | Floating, like GNOME |
|---|---|---|---|
| Windows | share the screen | full-height columns on a strip that runs past the screen | loose, with title bars to drag |
| Super+Left / Right | focus | focus, and scroll there | focus |
| Super+Shift+Left / Right | move | move the column | snap to that half |
| Super+Shift+Up / Down | move | move inside a stack | fill the screen / put back |
| Super+Alt+Left / Right | move into group | stack on the next column, or leave the stack | snap to that half |
| Super+L | split or tabs | column width: ⅓, ½, ⅔, full | |
| Super+T | float | take out of the strip, or put back | |
| Super+Alt+F | full width | full width | fill the screen |

Windows on a floating workspace have **minimise, maximise and close** buttons in their title bar, and a **dock** at the bottom shows every running app, also from other workspaces and minimised ones. Click an app to go to it, again to minimise it (or to reach its next window); middle-click opens another window, right-click lists its windows. The last button opens all installed apps.

![Dock](docs/dock.jpg)

On a scrolling workspace, Super+Shift+wheel and a three-finger swipe sideways also move along the strip; swipe up or down to change workspace. Sway has no such layouts itself: `bin/layouts` places floating windows for it, so no other compositor is needed.

## Themes

Open **Super+Space → Appearance → Theme builder**. Changes show on the desktop straight away, and closing the window without **Keep** puts everything back.

![Theme builder](docs/theme-builder.jpg)

- **Themes:** Tokyo Night, Catppuccin Mocha, Gruvbox, Nord, Rosé Pine, Dracula and Everforest, or save your own.
- **Colours:** 14 colours, with a warning when text would be hard to read. Icons and the built-in wallpapers follow along.
- **Style:** font, text sizes, rounded corners, and how solid the bar, menus, terminal and apps are.
- **Windows:** gaps, borders, title bars, layout, focus, animations and which apps float.

Files (Nautilus) and its folder icons follow along too. So do yazi, btop, bat, eza, lazygit, tmux and delta if you use their Tokyo Night themes. For Neovim with [tokyonight.nvim](https://github.com/folke/tokyonight.nvim), add this to the plugin's settings; open windows then change at once:

```lua
config = function(_, opts)
  require("tokyonight").setup(opts)
  pcall(dofile, vim.fn.expand("~/.config/sway/nvim.lua"))
end,
```

In a terminal: `theme list`, `theme apply nord`, `theme undo`, `theme reset`. Your themes are small files in `~/.config/nodots/themes` that you can share. Lines you edit by hand in the settings files are kept when the theme changes, unless the builder controls that same setting. Open GTK apps, yazi, btop and lazygit show new colours after a restart. Rounded corners are for the bar, menus and panels; Sway cannot round app windows.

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
tests/layouts.py              # scrolling and floating workspaces, on virtual screens (needs Sway, foot and grim)
```

## Credits

- Colours: [Tokyo Night](https://github.com/folke/tokyonight.nvim). Shortcuts: modelled on [Omarchy](https://omarchy.org).
- Menu icons: drawn from [Nerd Fonts](https://www.nerdfonts.com) Material Design glyphs with `extras/art/make-icons.py`.
- Downloaded at install where the distro lacks them: JetBrainsMono Nerd Font, [Bibata](https://github.com/ful1e5/Bibata_Cursor) and [adw-gtk3](https://github.com/lassekongo83/adw-gtk3).

## License

[MIT](LICENSE). The Tokyo Night fish colours and the Material Design glyphs in the menu icons come from the projects credited above and keep their own licenses.
