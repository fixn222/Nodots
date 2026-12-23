#!/usr/bin/python3
"""Themes: recolours and adjusts every settings file at once.
Usage: do theme [list | apply <name> | undo | reset | current | sync]     (no arguments: the Theme Builder window)

The installed files are the templates. A clean copy of each is kept in the state folder ("base"); applying a theme
swaps the Tokyo Night colours in it for the theme's colours and changes the lines named in SETTINGS. Lines you edit
by hand are noticed and carried over to the next theme. Your own themes: ~/.config/nodots/themes/*.json"""
import difflib, glob, hashlib, json, os, re, shutil, subprocess, sys
HOME = os.path.expanduser('~'); C = HOME + '/.config/sway'
STATE = (os.environ.get('XDG_STATE_HOME') or HOME + '/.local/state') + '/sway'; T = STATE + '/theme'
MINE = HOME + '/.config/nodots/themes'; ICONS = '.local/share/icons/TokyoNight-Sway/scalable/apps'
FILES = ['.config/' + f for f in ('sway/theme.conf sway/colors sway/waybar.css sway/panel.css sway/drawer.css sway/swayosd.css sway/mako.conf '
         'sway/fuzzel.ini sway/swaylock.conf mako/config foot/foot.ini fish/conf.d/tokyonight.fish gtk-3.0/gtk.css gtk-4.0/gtk.css starship.toml sway/nvim.lua').split()]
# Settings of other programs, when you have them with Tokyo Night colours. Every colour in these is changed, also ones that are not listed below.
APPS = ['.config/' + f for f in 'yazi/theme.toml btop/themes/tokyonight.theme bat/themes/tokyonight.tmTheme eza/theme.yml lazygit/config.yml tmux/tokyonight.conf delta.gitconfig'.split()]

# ---- colours
ROLES = {'bg': '1a1b26', 'surface': '24283b', 'overlay': '414868', 'muted': '787c99', 'text': 'c0caf5', 'accent': '7aa2f7', 'red': 'f7768e', 'orange': 'ff9e64',
         'yellow': 'e0af68', 'green': '9ece6a', 'teal': '73daca', 'cyan': '7dcfff', 'blue': '7aa2f7', 'purple': 'bb9af7'}
# Every other colour in the files: a role, or a mix of two (the number is the share of the second).
MIXES = {'16161e': ('bg', 'black', .15), '0f101a': ('bg', 'black', .35), '1f2335': ('bg', 'surface', .5), '292e42': ('surface', 'overlay', .2),
         '3b4261': ('surface', 'overlay', .75), '32344a': ('surface', 'overlay', .5), '444b6a': ('overlay', 'muted', .25), '283457': ('bg', 'accent', .22), '2a1b28': ('bg', 'red', .08),
         'a9b1d6': ('text', 'muted', .25), 'acb0d0': ('text', 'muted', .2), '8f98c4': ('muted', 'text', .3), '737aa2': ('muted',), '565f89': ('muted', 'bg', .2), '545c7e': ('muted', 'bg', .2),
         'ff7a93': ('red', 'text', .15), 'b9f27c': ('green', 'text', .15), '7da6ff': ('blue', 'text', .15), '0db9d7': ('cyan', 'text', .15), 'ad8ee6': ('purple',), '9d7cd8': ('purple',),
         '449dab': ('cyan',), '27a1b9': ('cyan',), '2ac3de': ('cyan',), 'ff007c': ('red',)}
HEX = re.compile(r'(?<![0-9a-z])([0-9a-f]{6})(?=(?:[0-9a-f]{2})?(?![0-9a-z]))', re.I)
RGB = re.compile(r'(?<=rgba\()(\d+),(\d+),(\d+)(?=,)')
BLUE = re.compile(r'regular4|bright4|\bblue\b|blue[_-]\d')   # lines that mean the colour blue, not the accent

def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def mix(a, b, t): return '%02x%02x%02x' % tuple(round(x + (y - x) * t) for x, y in zip(rgb(a), rgb(b)))
def contrast(a, b):
    def lum(h): return sum(k * (c / 12.92 if c <= .03928 else ((c + .055) / 1.055) ** 2.4) for k, c in zip((.2126, .7152, .0722), (v / 255 for v in rgb(h))))
    x, y = sorted((lum(a), lum(b))); return (y + .05) / (x + .05)
def warnings(c):
    return [f'{what} is hard to read ({r:.1f}, should be {need} or more)' for what, a, b, need in
            (('Text on the background', 'text', 'bg', 4.5), ('Quiet text', 'muted', 'bg', 3), ('Text on the accent colour', 'bg', 'accent', 3)) if (r := contrast(c[a], c[b])) < need]
def table(c):
    """Tokyo Night colour -> this theme's colour. Unchanged roles keep every exact shade."""
    full = {**c, 'black': '000000'}; out = {h: c[r] for r, h in ROLES.items() if r != 'blue'}
    for h, (a, *rest) in MIXES.items():
        same = all(r == 'black' or c[r] == ROLES[r] for r in (a, *rest[:1]))
        out[h] = h if same else mix(full[a], full[rest[0]], rest[1]) if rest else full[a]
    return out
def shifter(t, soft=1):
    """For colours that are not in the table: each moves the way the nearest ones in the table moved."""
    pairs = [(rgb(a), [y - x for x, y in zip(rgb(a), rgb(b))]) for a, b in t.items()]
    def shift(p):
        w = [1 / (sum((x - y) ** 2 for x, y in zip(p, a)) + soft) ** 1.5 for a, _ in pairs]; s = sum(w)
        return [max(0, min(255, round(p[i] + sum(k * m[i] for k, (_, m) in zip(w, pairs)) / s))) for i in range(3)]
    return shift
def recolour(line, t, blue, other=None):
    if blue and BLUE.search(line): t = {**t, ROLES['blue']: blue}
    def six(m): h = m[1].lower(); n = t.get(h) or ('%02x%02x%02x' % tuple(other(rgb(h))) if other else h); return m[1] if n == h else n
    line = HEX.sub(six, line)
    def triple(m): n = t.get('%02x%02x%02x' % tuple(map(int, m.groups()))) if max(map(int, m.groups())) < 256 else None; return '%d,%d,%d' % rgb(n) if n else m[0]
    return RGB.sub(triple, line)

# ---- settings: key: (page, label, kind, choices or range, rules). A rule is (file, pattern whose group is the value[, how to write it]).
def dec(v): return f'{v:.2f}'.lstrip('0')
def hexa(v): return '%02x' % round(v * 255)
def onoff(yes, no): return lambda v: yes if v else no
def small(n): return lambda v: str(min(v, n))
S = '.config/sway/'; theme_conf = S + 'theme.conf'
SETTINGS = {
 'font': ('Style', 'Font', 'font', None, [(S + 'waybar.css', r'font-family: "([^"]+)"')] + [(S + f, r'font-family: "([^"]+)"') for f in ('panel.css', 'drawer.css', 'swayosd.css')] +
          [(theme_conf, r'^font pango:(.+) \d+$'), (S + 'fuzzel.ini', r'^font=(.+):size'), (S + 'swaylock.conf', r'^font=(.+)$'), (S + 'mako.conf', r'^font=(.+) \d+$'), ('.config/mako/config', r'^font=(.+) \d+$'), ('.config/foot/foot.ini', r'^font=(.+):size')]),
 'term_size': ('Style', 'Terminal text size', 'int', (7, 20), [('.config/foot/foot.ini', r'^font=.+:size=(\d+)')]),
 'bar_size': ('Style', 'Bar text size', 'int', (9, 16), [(S + 'waybar.css', r'(?:^\* .*|#workspaces button \{.*)font-size: (\d+)px')]),
 'corners': ('Style', 'Rounded corners', 'int', (0, 24), [(S + 'waybar.css', r'^\.modules-left.*border-radius: (\d+)px'), (S + 'waybar.css', r'^(?:#workspaces button|#custom-menu).*border-radius: (\d+)px', small(8)),
          (S + 'panel.css', r'^#panel \{.*border-radius: (\d+)px'), (S + 'drawer.css', r'^#panel \{.*border-radius: (\d+)px'), (S + 'drawer.css', r'^#side \{.*border-radius: (\d+px 0 0 \d+px)', lambda v: '{0}px 0 0 {0}px'.format(max(v - 1, 0))),
          (S + 'swayosd.css', r'^window#osd \{.*border-radius: (\d+)px'), (S + 'fuzzel.ini', r'^radius=(\d+)'), (S + 'mako.conf', r'^border-radius=(\d+)'), ('.config/mako/config', r'^border-radius=(\d+)')]),
 'bar_alpha': ('Style', 'Bar solidity', 'alpha', (.2, 1), [(S + 'waybar.css', r'^\.modules-left.*background: rgba\(\d+,\d+,\d+,([\d.]+)', dec)]),
 'menu_alpha': ('Style', 'Menu and panel solidity', 'alpha', (.4, 1), [(S + 'panel.css', r'^#panel \{ background: rgba\(\d+,\d+,\d+,([\d.]+)', dec), (S + 'drawer.css', r'^#panel \{ background: rgba\(\d+,\d+,\d+,([\d.]+)', dec),
          (S + 'swayosd.css', r'^window#osd \{ background: rgba\(\d+,\d+,\d+,([\d.]+)', dec), (S + 'fuzzel.ini', r'^background=[0-9a-f]{6}([0-9a-f]{2})', hexa),
          (S + 'mako.conf', r'\A(?:.*\n)*?background-color=#[0-9a-f]{6}([0-9a-f]{2})', hexa), ('.config/mako/config', r'\A(?:.*\n)*?background-color=#[0-9a-f]{6}([0-9a-f]{2})', hexa)]),
 'term_alpha': ('Style', 'Terminal solidity', 'alpha', (.3, 1), [('.config/foot/foot.ini', r'^alpha=([\d.]+)', lambda v: f'{v:.2f}')]),
 'app_alpha': ('Style', 'App window solidity', 'alpha', (.5, 1), [(f'.config/gtk-{v}.0/gtk.css', r'window[_-]bg[_-]color:? rgba\(\d+,\d+,\d+,([\d.]+)', dec) for v in (3, 4)]),
 'match_wallpaper': ('Style', 'Recolour the built-in wallpapers', 'bool', None, [(S + 'colors', r'^match=([01])', onoff('1', '0'))]),
 'gaps_inner': ('Windows', 'Gap between windows', 'int', (0, 40), [(theme_conf, r'^gaps inner (\d+)'), (theme_conf, r'^set \$gaps_inner (\d+)')]),
 'gaps_outer': ('Windows', 'Gap at the screen edge', 'int', (0, 40), [(theme_conf, r'^gaps outer (\d+)'), (theme_conf, r'^set \$gaps_outer (\d+)')]),
 'border': ('Windows', 'Border thickness', 'int', (0, 8), [(theme_conf, r'^default(?:_floating)?_border \w+ (\d+)')]),
 'titles': ('Windows', 'Title bars', 'bool', None, [(theme_conf, r'^default(?:_floating)?_border (\w+)', onoff('normal', 'pixel'))]),
 'title_align': ('Windows', 'Title position', ['left', 'center', 'right'], None, [(theme_conf, r'^title_align (\w+)')]),
 'smart_gaps': ('Windows', 'No gaps around a single window', 'bool', None, [(theme_conf, r'^smart_gaps (\w+)', onoff('on', 'off'))]),
 'smart_borders': ('Windows', 'No border on a single window', 'bool', None, [(theme_conf, r'^smart_borders (\w+)', onoff('on', 'off'))]),
 'layout': ('Windows', 'Layout of new workspaces', ['default', 'tabbed', 'stacking'], None, [(theme_conf, r'^workspace_layout (\w+)')]),
 'autotile': ('Windows', 'Split along the longer side', 'bool', None, [(theme_conf, r'^exec_always \S+/do autotile (\w+)', onoff('on', 'off'))]),
 'focus_mouse': ('Windows', 'Focus follows the mouse', 'bool', None, [(theme_conf, r'^focus_follows_mouse (\w+)', onoff('yes', 'no'))]),
 'warp': ('Windows', 'Mouse follows the focus', ['output', 'container', 'none'], None, [(theme_conf, r'^mouse_warping (\w+)')]),
 'animations': ('Windows', 'Animations', 'bool', None, []),   # the same switch as "do animations"
 'floats': ('Windows', 'Apps that always float', 'apps', None, [(theme_conf, r'^for_window \[app_id="\(\?i\)\^\((.*)\)\$"\] floating enable$', lambda v: '|'.join(v.split()))]),
}
FLAG = STATE + '/no-animations'

def check(theme):
    """Themes can come from other people and end up in files that can start programs, so accept only plain values."""
    c = theme.get('colors', {}); look = theme.get('look', {}); ok = {}
    if not isinstance(c, dict) or not isinstance(look, dict): raise ValueError('not a theme')
    for r in ROLES:
        v = str(c.get(r, c.get('blue', '') if r == 'accent' else '')).lstrip('#').lower()
        if not re.fullmatch('[0-9a-f]{6}', v): raise ValueError(f'colour "{r}" is missing or not like #1a2b3c')
        ok[r] = v
    for k, v in look.items():
        if k not in SETTINGS: raise ValueError(f'unknown setting "{k}"')
        kind, lim = SETTINGS[k][2:4]
        good = (v in kind if isinstance(kind, list) else type(v) is bool if kind == 'bool' else type(v) is int and lim[0] <= v <= lim[1] if kind == 'int' else
                type(v) in (int, float) and lim[0] <= v <= lim[1] if kind == 'alpha' else isinstance(v, str) and bool(re.fullmatch(r'[\w .+-]+' if kind == 'font' else r'[\w.-]+( [\w.-]+)*', v, re.A)))
        if not good: raise ValueError(f'setting "{k}" cannot be {v!r}')
    return {'name': re.sub(r'[^\w .+()-]', '', str(theme.get('name', 'Theme')))[:40] or 'Theme', 'colors': ok, **({'look': look} if 'look' in theme else {})}

# ---- files
def read(p):
    try:
        with open(p, encoding='utf-8') as f: return f.read()
    except FileNotFoundError: return None
def write(p, text):
    p = os.path.realpath(p); os.makedirs(os.path.dirname(p), exist_ok=True); tmp = f'{p}.{os.getpid()}.tmp'
    with open(tmp, 'w', encoding='utf-8') as f: f.write(text)
    if os.path.exists(p): os.chmod(tmp, os.stat(p).st_mode & 0o7777)
    os.replace(tmp, p)
def load(p, default=None): s = read(p); return json.loads(s) if s else default
def save(p, v): write(p, json.dumps(v, indent=1) + '\n')
def files(): return FILES + APPS + [f'{ICONS}/{os.path.basename(p)}' for p in glob.glob(f'{HOME}/{ICONS}/tn-*.svg')]

MADE = {}
def make(rel, text, theme):
    blue = theme['colors']['blue']; t = table(theme['colors'])
    if rel.endswith('.svg'): return recolour(text, {**t, ROLES['blue']: blue}, None)
    if rel in APPS:      # slower, so remember it while a slider moves
        key = rel, text, tuple(theme['colors'].values())
        if key not in MADE: shift = None if theme['colors'] == ROLES else shifter(t); MADE[key] = ''.join(recolour(l, t, blue, shift) for l in text.splitlines(True))
        return MADE[key]
    text = ''.join(recolour(l, t, blue) for l in text.splitlines(True))
    for k, v in theme['look'].items():
        for f, pattern, *how in SETTINGS[k][4]:
            if f == rel:
                new = how[0](v) if how else str(v)
                text = re.sub(pattern, lambda m: m[0][:m.start(1) - m.start()] + new + m[0][m.end(1) - m.start():], text, flags=re.M)
    return text
def sync():
    """Return the clean copy of every file, after taking over what was edited by hand since the last theme."""
    now = current(); back = {v: k for k, v in reversed(table(now['colors']).items())}; out = {}
    for rel in files():
        cur, base, made = read(f'{HOME}/{rel}'), read(f'{T}/base/{rel}'), read(f'{T}/made/{rel}')
        if cur is None: continue
        if base is None or made is None: new = cur
        elif cur == made: new = base
        else:
            a, b, c = made.splitlines(True), base.splitlines(True), cur.splitlines(True); new = ''
            for op, i, j, k, l in difflib.SequenceMatcher(None, a, c, False).get_opcodes():
                new += ''.join(b[i:j]) if op == 'equal' else ''.join(recolour(x, back, None) for x in c[k:l])
        if new != base: write(f'{T}/base/{rel}', new)
        if cur != made: write(f'{T}/made/{rel}', cur)
        out[rel] = new
    return out
def current():
    t = load(T + '/current.json') or {'name': 'Tokyo Night', 'colors': dict(ROLES), 'look': {}}
    if 'animations' in t['look']: t['look']['animations'] = not os.path.exists(FLAG)
    return t
def values(theme, base):
    """What each setting is now: the theme's value, or the one in the file."""
    out = {}
    for k, (_, _, kind, _, rules) in SETTINGS.items():
        if k in theme['look']: out[k] = theme['look'][k]; continue
        if k == 'animations': out[k] = not os.path.exists(FLAG); continue
        m = re.search(rules[0][1], base.get(rules[0][0], ''), re.M)
        if m: v = m[1]; out[k] = int(v) if kind == 'int' else float(v) if kind == 'alpha' else v in ('on', 'yes', '1', 'normal') if kind == 'bool' else v.replace('|', ' ') if kind == 'apps' else v
    return out

# ---- themes
def slug(name): return re.sub(r'[^a-z0-9]+', '-', name.lower().replace('é', 'e')).strip('-')
def themes():
    out = {}
    for d in (C + '/themes', MINE):
        for p in sorted(glob.glob(d + '/*.json')):
            try: t = check(load(p) or {}); t['mine'] = d == MINE; t['file'] = p; out[os.path.basename(p)[:-5]] = t
            except (ValueError, AttributeError, TypeError) as e: print(f'{p}: {e}', file=sys.stderr)
    return out
def merged(t, now): return {'name': t['name'], 'colors': dict(t['colors']), 'look': dict(t.get('look', now['look']))}   # a plain palette keeps your settings

def folders(accent):
    """Folder icons in the accent colour, for the file manager: repainted copies of the blue Papirus ones."""
    d = f'{HOME}/{os.path.dirname(os.path.dirname(ICONS))}/scalable/places'; src = '/usr/share/icons/Papirus/64x64/places/'
    if (read(d + '/.accent') or ROLES['accent']) == accent or not os.path.isdir(src): return False
    shutil.rmtree(d, ignore_errors=True); os.makedirs(d)      # nothing here for the original accent: plain Papirus
    if accent == ROLES['accent']: return True
    paint = {'5294e2': accent, '4877b1': mix(accent, '000000', .22), '1d344f': mix(accent, '000000', .65)}
    for f in os.listdir(src):
        to = os.path.basename(os.path.realpath(src + f))
        if os.path.islink(src + f) and re.match(r'(folder|user)-blue(-|\.)', to): write(f'{d}/{f}', re.sub('|'.join(paint), lambda m: paint[m[0]], read(src + to)))
    write(d + '/.accent', accent); return True

# ---- show it
def quiet(*cmd): subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
def sway(*cmds): subprocess.run(['swaymsg', '-q', '; '.join(cmds)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
def terminals(ini):
    """Recolour the open foot windows, by sending them the colours the way a program would."""
    v = dict(re.findall(r'^(\w+)=([0-9a-f]{6})$', ini, re.M)); a = re.search(r'^alpha=([\d.]+)', ini, re.M)
    if 'background' not in v: return
    seq = f'\033]10;#{v["foreground"]}\033\\\033]11;[{round(float(a[1] if a else 1) * 100)}]#{v["background"]}\033\\'
    if (cur := re.search(r'^(?:cursor|color)=[0-9a-f]{6} ([0-9a-f]{6})$', ini, re.M)): seq += f'\033]12;#{cur[1]}\033\\'
    seq += ''.join(f'\033]4;{n + 8 * hi};#{v[k]}\033\\' for hi, w in enumerate(('regular', 'bright')) for n in range(8) if (k := f'{w}{n}') in v)
    foots = subprocess.run(['pgrep', '-u', str(os.getuid()), '-x', 'foot'], capture_output=True, text=True).stdout.split()
    for pid in foots:
        for child in (read(f'/proc/{pid}/task/{pid}/children') or '').split():
            try:
                tty = os.readlink(f'/proc/{child}/fd/0')
                if tty.startswith('/dev/pts/'):
                    fd = os.open(tty, os.O_WRONLY | os.O_NOCTTY | os.O_NONBLOCK)
                    try: os.write(fd, seq.encode())
                    finally: os.close(fd)
            except OSError: pass
def apps(names, final):
    """Programs that can change while they are open. The others follow the next time they start."""
    if 'nvim.lua' in names:
        for sock in glob.glob(os.environ.get('XDG_RUNTIME_DIR', '/nowhere') + '/nvim.*'):
            quiet('timeout', '3', 'nvim', '--server', sock, '--remote-expr', f"execute('luafile {C}/nvim.lua')")
    if 'tokyonight.conf' in names: quiet('tmux', 'source-file', HOME + '/.config/tmux/tokyonight.conf')
    if final and os.path.exists(HOME + '/.config/bat/themes'):
        for b in ('bat', 'batcat'):
            if shutil.which(b): quiet(b, 'cache', '--build'); break
    if final and subprocess.run(['pgrep', '-u', str(os.getuid()), '-x', 'nautilus'], stdout=subprocess.DEVNULL).returncode == 0:
        tree = subprocess.run(['swaymsg', '-t', 'get_tree'], capture_output=True, text=True).stdout
        if 'org.gnome.Nautilus' in tree: quiet('notify-send', '-a', 'sway', '-i', f'{HOME}/{ICONS}/tn-theme.svg', 'Close and reopen Files', 'to see the new colours there')
        else: quiet('nautilus', '-q')      # it stays in memory with the old colours
def show(changed, theme, final):
    if not os.environ.get('SWAYSOCK'): return
    names = {os.path.basename(c) for c in changed}; conf = read(f'{HOME}/{theme_conf}') or ''
    if 'foot.ini' in names: terminals(read(HOME + '/.config/foot/foot.ini'))
    apps(names, final)
    if 'mako.conf' in names: quiet('makoctl', 'reload')
    if 'colors' in names:
        if os.path.exists(STATE + '/wallpaper'): os.utime(STATE + '/wallpaper')      # so the lock screen picture is made again
        if not final: quiet(C + '/bin/do', 'wallpaper', 'restore')      # the reload below does it otherwise
    if final:
        sway('reload')      # also restarts the bar and the helpers
        if subprocess.run(['pkill', '-u', str(os.getuid()), '-x', 'swayosd-server']).returncode == 0: quiet('swayosd-server', '--style', C + '/swayosd.css')
    elif 'waybar.css' in names: quiet('pkill', '-USR2', '-u', str(os.getuid()), '-x', 'waybar')
    if 'theme.conf' in names or final:
        live = re.findall(r'^((?:client\.|font |default_|smart_|title_align |focus_follows_mouse |mouse_warping ).*)$', conf, re.M)
        gap = [f'gaps {w} all set {n}' for w, n in re.findall(r'^gaps (inner|outer) (\d+)', conf, re.M)]
        b = re.search(r'^default_border (.+)$', conf, re.M)
        for l in live: sway(l)
        sway(*gap, *([f'[tiling] border {b[1]}'] if b else []))

def put(theme, final=True):
    """Write every file for this theme and show it. Returns the files that changed."""
    base = sync(); changed = []
    for rel, text in base.items():
        new = make(rel, text, theme)
        if new != read(f'{T}/made/{rel}'): write(f'{HOME}/{rel}', new); write(f'{T}/made/{rel}', new); changed.append(rel)
    if 'animations' in theme['look'] and theme['look']['animations'] == os.path.exists(FLAG):
        if theme['look']['animations']: os.remove(FLAG)
        else: write(FLAG, '')
        if not final: quiet(C + '/bin/do', 'fade-windows')
    folders(theme['colors']['accent']); save(T + '/current.json', theme); show(changed, theme, final); return changed
PENDING = T + '/pending.json'; HISTORY = T + '/history.json'   # pending: what to go back to while the builder is trying something
def before(): t = current(); return {**t, 'look': {**t['look'], 'animations': not os.path.exists(FLAG)}}
def preview(theme):
    if not os.path.exists(PENDING): save(PENDING, before())
    return put(theme, False)
def keep():
    if (old := load(PENDING)): save(HISTORY, (load(HISTORY, []) + [old])[-20:]); os.remove(PENDING)
    show([], current(), True)
def revert():
    if (old := load(PENDING)): put(old); os.remove(PENDING)
def apply(theme):
    if not os.path.exists(PENDING): save(PENDING, before())
    put(theme); save(HISTORY, (load(HISTORY, []) + [load(PENDING)])[-20:]); os.remove(PENDING)
def undo():
    h = load(HISTORY, [])
    if not h: return None
    put(h[-1]); save(HISTORY, h[:-1]); return h[-1]['name']

def wallpaper(path):
    """Print the picture to show: a built-in wallpaper is repainted in the theme's colours, your own are left alone."""
    now = current(); c = now['colors']; m = re.search(r'^match=(\d)', read(C + '/colors') or '', re.M)
    if c == ROLES or not path.startswith(C + '/backgrounds/') or (m and m[1] == '0'): return path
    d = STATE + '/wallpapers'; out = f'{d}/{hashlib.sha1((path + json.dumps(c, sort_keys=True)).encode()).hexdigest()[:16]}.png'
    if os.path.exists(out): return out
    os.makedirs(d, exist_ok=True)
    # a table for every colour: each one moves the way the nearest theme colours moved
    shift = shifter({**table(c), '000000': '000000', 'ffffff': 'ffffff'}, 60)
    px = [' '.join(map(str, shift((r * 17, g * 17, b * 17)))) for b in range(16) for g in range(16) for r in range(16)]
    lut = f'{out}.{os.getpid()}.ppm'; write(lut, 'P3 64 64 255\n' + '\n'.join(px) + '\n'); tmp = f'{out}.{os.getpid()}.png'
    im = 'magick' if any(os.access(p + '/magick', os.X_OK) for p in os.environ.get('PATH', '').split(':')) else 'convert'
    good = subprocess.run([im, path, lut, '-hald-clut', '-depth', '8', '-define', 'png:compression-level=1', tmp], stderr=subprocess.DEVNULL).returncode == 0
    os.remove(lut)
    if not good: return path
    os.replace(tmp, out)
    for old in sorted(glob.glob(d + '/*.png'), key=os.path.getmtime)[:-12]: os.remove(old)
    return out

def main(a):
    cmd = a[0] if a else 'help'
    if cmd == 'list':
        now = current()['name']
        for k, t in themes().items(): print(f'{"*" if t["name"] == now else " "} {k:<20}  {t["name"]}{"  (yours)" if t["mine"] else ""}')
    elif cmd == 'apply' and len(a) > 1:
        t = themes().get(slug(' '.join(a[1:])))
        if not t: sys.exit('No such theme. See: do theme list')
        apply(merged(t, current())); print('Now using ' + t['name'])
    elif cmd == 'undo': n = undo(); print('Back to ' + n if n else 'Nothing to undo')
    elif cmd == 'reset': apply({'name': 'Tokyo Night', 'colors': dict(ROLES), 'look': {}}); print('Back to how it was installed')
    elif cmd == 'current': print(json.dumps(current(), indent=1))
    elif cmd == 'sync': sync()
    elif cmd == 'reapply': put(current())      # after an update replaced the files
    elif cmd == 'recover': revert()            # the computer went down while the builder was trying something
    elif cmd == 'wallpaper' and len(a) > 1: print(wallpaper(a[1]))
    else: sys.exit(__doc__)
if __name__ == '__main__': main(sys.argv[1:])
