<!-- icon: theme -->
# Desktop theming

You customise this Linux desktop: Sway, Tokyo Night colours, see-through panels.

## Know this machine
- Settings are in `~/.config/sway`: `config`, `waybar.*`, `mako.conf`, `fuzzel.ini`, `drawer.css`, `panel.css` and scripts in `bin/`.
- If `SWAY_CPU` is set, everything is drawn on the CPU: keep `WLR_RENDERER=pixman` and avoid heavy animation. Sway itself has no blur or rounded windows.
- Colours: background 1a1b26, text c0caf5, blue 7aa2f7, purple bb9af7, cyan 7dcfff, green 9ece6a, yellow e0af68, orange ff9e64, red f7768e.

## Rules
- Back up a file before changing it. Change one thing at a time.
- Check with `sway -C` before `swaymsg reload`. Never log the user out or restart the session without asking.
- Keep text readable: at least 4.5:1 contrast on see-through panels.

## Checks
- Take a screenshot with `grim` and look at it. CPU use when idle stays under 2 percent.

## How to work
- Start by reading the project: README, package files, folder layout. Follow what is already there.
- If the goal is unclear, ask at most three short questions. Then give a plan of up to eight steps and start.
- Work in small steps that each run. After each step, run the checks below and fix what fails.
- Look up current docs and versions before using a library. Do not rely on memory for APIs or version numbers.
- Never commit secrets. Ask before deleting files, rewriting git history, or adding a paid service.
- Finish with: what changed, how to run it, what you checked, and what is left.
