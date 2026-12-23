# Nodots

**Dotfiles for people with too many dots.**

My graphics card broke and started filling the screen with dots. So I built a desktop that can draw everything on the CPU: no GPU, no dots. Then I made it look good.

It is a see-through Tokyo Night setup for [Sway](https://swaywm.org) with Omarchy-style shortcuts, its own menus and dropdown panels, and an install script for the main Linux families. It works on healthy graphics cards too.

![Desktop](docs/desktop.jpg)

- **[Three layouts](#layouts):** tiling, scrolling like niri, or floating like GNOME, chosen per workspace
- **[Window buttons and a dock](#window-buttons-and-dock)** on floating workspaces
- **[Menus](#menus)** that find any app, task or shortcut as you type
- **[Panels](#panels)** for Wi-Fi, Bluetooth, volume and notifications
- **[Theme builder](#themes)** with seven themes, or your own colours
- **[Capture tools](#capture-tools):** screenshots, recording, colour picker, copy text from the screen
- **[Everyday extras](#everyday-extras):** drop-down terminal, clipboard history, reminders, AI agents and more
- **[CPU mode](#cpu-mode-and-speed)** for broken graphics cards

**[Install](#install)** · **[Shortcuts](#main-shortcuts)** · **[All pictures](docs/README.md)**

## Features

### Layouts

Each workspace can arrange its windows in its own way. **Click the number of the workspace you are on**, or press Super+Shift+L, to go to the next layout. The icon beside the numbers shows which one is active; right-click it for a list. Each number keeps its layout, also after you log out.

**Tiling:** windows share the screen, and new ones split the longer side. This is the picture at the top.

**Scrolling:** full-height columns on a strip that runs past the edge of the screen. Opening a window never makes the others smaller.

![Scrolling workspace](docs/layout-scrolling.jpg)

**Floating:** loose windows that you drag by their title bar.

![Floating workspace with a dock](docs/layout-floating.jpg)

What the shortcuts do in each layout:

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

On a scrolling workspace, Super+Shift+wheel and a three-finger swipe sideways also move along the strip; swipe up or down to change workspace. Sway has no such layouts itself: `bin/layouts` places floating windows for it, so no other compositor is needed.

### Window buttons and dock

On a floating workspace every window has **minimise, maximise and close** buttons in its title bar, and a **dock** at the bottom shows every running app. That includes apps on other workspaces and minimised ones, which are faded.

![Dock](docs/dock.jpg)

- **Click** an app to go to it. Click it again to minimise it, or to reach its next window.
- **Middle-click** opens another window; **right-click** lists its windows and can close them.
- The last button opens all installed apps.

### Menus

<table>
<tr>
<td width="50%" valign="top"><img src="docs/menu-main.jpg" alt="Main menu"><br><b>Main menu</b> · Super+Space<br>Type to find any app or task.</td>
<td width="50%" valign="top"><img src="docs/app-drawer.jpg" alt="App drawer"><br><b>App drawer</b> · Super+Alt+Space<br>Every app, sorted into groups.</td>
</tr>
<tr>
<td width="50%" valign="top"><img src="docs/menu-keybindings.jpg" alt="Shortcuts"><br><b>Shortcuts</b> · Super+K<br>Search every shortcut, so there is nothing to memorise.</td>
<td width="50%" valign="top"><img src="docs/menu-toggle.jpg" alt="Toggles"><br><b>Toggles</b> · Super+Ctrl+O<br>Night light, idle lock, animations, Bluetooth and more.</td>
</tr>
</table>

### Panels

Click an icon in the bar, or use the shortcut.

<table>
<tr>
<td width="50%" valign="top"><img src="docs/panel-wifi.jpg" alt="Wi-Fi"><br><b>Wi-Fi</b> · Super+Ctrl+N<br>Join, disconnect and forget networks.</td>
<td width="50%" valign="top"><img src="docs/panel-bluetooth.jpg" alt="Bluetooth"><br><b>Bluetooth</b> · Super+Ctrl+B<br>Pair and connect devices.</td>
</tr>
<tr>
<td width="50%" valign="top"><img src="docs/panel-volume.jpg" alt="Volume"><br><b>Volume</b> · Super+Ctrl+A<br>Outputs, microphone, and the volume of every app.</td>
<td width="50%" valign="top"><img src="docs/panel-notifications.jpg" alt="Notifications"><br><b>Notifications</b> · Super+Ctrl+comma<br>What you missed. Right-click the bell to silence them.</td>
</tr>
</table>

### Themes

Open **Super+Space → Appearance → Theme builder**. Changes show on the desktop straight away, and closing the window without **Keep** puts everything back.

![Theme builder](docs/theme-builder.jpg)

- **Themes:** Tokyo Night, Catppuccin Mocha, Gruvbox, Nord, Rosé Pine, Dracula and Everforest, or save your own.
- **Colours:** 14 colours, with a warning when text would be hard to read. Icons and the built-in wallpapers follow along.
- **Style:** font, text sizes, rounded corners, and how solid the bar, menus, terminal and apps are.
- **Windows:** gaps, borders, title bars, layout, focus, animations and which apps float.

In a terminal: `theme list`, `theme apply nord`, `theme undo`, `theme reset`.

<details>
<summary>Which apps follow the theme, Neovim setup and sharing themes</summary>

Files (Nautilus) and its folder icons follow along too. So do yazi, btop, bat, eza, lazygit, tmux and delta if you use their Tokyo Night themes. For Neovim with [tokyonight.nvim](https://github.com/folke/tokyonight.nvim), add this to the plugin's settings; open windows then change at once:

```lua
config = function(_, opts)
  require("tokyonight").setup(opts)
  pcall(dofile, vim.fn.expand("~/.config/sway/nvim.lua"))
end,
```

Your themes are small files in `~/.config/nodots/themes` that you can share. Lines you edit by hand in the settings files are kept when the theme changes, unless the builder controls that same setting. Open GTK apps, yazi, btop and lazygit show new colours after a restart. Rounded corners are for the bar, menus and panels; Sway cannot round app windows.

</details>

### Capture tools

<table>
<tr>
<td width="50%" valign="top"><img src="docs/screenshot-tool.jpg" alt="Screenshot"><br><b>Screenshot</b> · Print<br>Select an area; it is saved and copied in one go. Shift+Print takes the whole screen.</td>
<td width="50%" valign="top"><img src="docs/screen-recording.jpg" alt="Screen recording"><br><b>Screen recording</b> · Alt+Print<br>Select an area to record. Press it again to stop.</td>
</tr>
<tr>
<td width="50%" valign="top"><img src="docs/copy-text-from-screen.jpg" alt="Copy text from the screen"><br><b>Copy text from the screen</b> · Super+Ctrl+Print<br>Reads the text in any picture or window.</td>
<td width="50%" valign="top"><img src="docs/color-picker.jpg" alt="Colour picker"><br><b>Colour picker</b> · Super+Print<br>Click anywhere to copy the colour code.</td>
</tr>
</table>

### Everyday extras

<table>
<tr>
<td width="50%" valign="top"><img src="docs/drop-down-terminal.jpg" alt="Drop-down terminal"><br><b>Drop-down terminal</b> · Super+`<br>Appears over everything and hides again.</td>
<td width="50%" valign="top"><img src="docs/clipboard.jpg" alt="Clipboard history"><br><b>Clipboard history</b> · Super+Ctrl+V<br>Text and pictures you copied earlier.</td>
</tr>
<tr>
<td width="50%" valign="top"><img src="docs/menu-agents.jpg" alt="AI agents"><br><b>AI agents</b> · Super+Alt+A<br>Start an AI coding tool (Claude Code, Codex, Gemini or OpenCode) in a project, with one of 14 ready-made roles.</td>
<td width="50%" valign="top"><img src="docs/reminder.jpg" alt="Reminders"><br><b>Reminders</b> · Super+Ctrl+R<br>Get a message in so many minutes.</td>
</tr>
<tr>
<td width="50%" valign="top"><img src="docs/scale.jpg" alt="Display scale"><br><b>Display scale</b> · Super+Ctrl+D<br>Make everything larger or smaller.</td>
<td width="50%" valign="top"><img src="docs/lock-screen.jpg" alt="Lock screen"><br><b>Lock screen</b> · Super+Ctrl+L<br>A soft, darker copy of your wallpaper. Also locks after five minutes away.</td>
</tr>
</table>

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
