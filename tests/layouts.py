#!/usr/bin/python3
"""Tests the scrolling and floating workspaces on virtual screens, never on your own desktop. Each scenario gets its own Sway.
Usage: tests/layouts.py [scenario...]      Pictures: $OUT (default /tmp/nodots-layouts)"""
import json, os, shutil, signal, subprocess, sys, tempfile, time
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.environ.get('OUT', '/tmp/nodots-layouts')

def msg(*a): return subprocess.run(['swaymsg', *a], capture_output=True, text=True).stdout
def tree(): return json.loads(msg('-r', '-t', 'get_tree'))
def tick(what): msg('-q', '-t', 'send_tick', 'layout ' + what); time.sleep(.12)
def do(cmd): tick('run ' + cmd)
class W:
    def __init__(self, n, ws, out, floating):
        d = n['deco_rect']['height'] if floating else 0; r = n['rect']
        self.id, self.x, self.y, self.w, self.h = n['id'], r['x'], r['y'] - d, r['width'], r['height'] + d
        self.ws, self.out, self.floating, self.focused, self.border, self.marks, self.name = ws, out, floating, n['focused'], n['border'], n['marks'], n['name']
def wins(ws=None):
    out = []
    def go(n, w, o, f):
        if n.get('pid'): out.append(W(n, w, o, f)); return
        for c in n['nodes']: go(c, w, o, f)
    for o in tree()['nodes']:
        for w in o['nodes']:
            for n in w['nodes']: go(n, w['name'], o['name'], False)
            for n in w['floating_nodes']: go(n, w['name'], o['name'], True)
    return sorted((w for w in out if ws is None or w.ws == ws), key=lambda w: w.id)
def area(ws): return next(w['rect'] for o in tree()['nodes'] for w in o['nodes'] if w['name'] == ws)
bad = 0
def ok(name, test, detail=lambda: ''):
    """Wait up to 4 seconds for something to become true."""
    global bad
    begun = time.time(); end = begun + 4
    while True:
        try: good = test()
        except (IndexError, StopIteration, ValueError, KeyError): good = False
        if good or time.time() > end: break
        time.sleep(.05)
    if good: print('ok    ' + name + (f'  (slow: {time.time() - begun:.1f} s)' if time.time() - begun > 1 else ''))
    else: bad = 1; print(f'FAIL  {name}  {detail() or [(w.id, w.ws, w.x, w.y, w.w, w.h, w.floating, w.focused, w.border) for w in wins()]}')
def near(a, b, by=24): return abs(a - b) <= by
def term(n=1):
    for _ in range(n):
        k = len(wins()); subprocess.Popen(['foot', '-c', os.path.expanduser('~/.config/sway/foot.ini'), 'sh', '-c', 'exec sleep 600'], stderr=subprocess.DEVNULL)
        end = time.time() + 5
        while len(wins()) == k and time.time() < end: time.sleep(.05)
        time.sleep(.15)
def focus(): return next((w for w in wins() if w.focused), None)
def shot(name): time.sleep(.3); subprocess.run(['grim', f'{OUT}/{name}.png'])
def mode(): return json.loads(open(os.environ['XDG_RUNTIME_DIR'] + '/nodots-layout').read().splitlines()[-1])['class']
def order(ws='1'): return [w.id for w in sorted(wins(ws), key=lambda w: (w.x, w.y))]

def scroll():
    term(4); ids = [w.id for w in wins()]; a = area('1'); before = {w.id: (w.x, w.y, w.w, w.h) for w in wins()}
    tick('next'); ok('bar says scroll', lambda: mode() == 'scroll'); ok('columns keep the order', lambda: order() == ids)
    ok('columns are half wide and full height', lambda: all(near(w.w, (a['width'] - 10) / 2) and near(w.h, a['height']) for w in wins()))
    ok('the last window is in view', lambda: focus().id == ids[3] and near(focus().x + focus().w, a['x'] + a['width'])); shot('scroll-end')
    ok('columns do not overlap', lambda: all(q.x - p.x - p.w in range(5, 20) for p, q in zip(*(lambda s: (s, s[1:]))(sorted(wins(), key=lambda w: w.x)))))
    for i in (2, 1, 0): do('focus left'); ok(f'focus left to {i}', lambda: focus().id == ids[i] and near(focus().x, a['x'] if i < 2 else a['x']) or focus().id == ids[i] and focus().x >= a['x'])
    ok('strip is at the start', lambda: near(wins()[0].x, a['x'], 2)); do('focus left'); ok('no wrap at the edge', lambda: focus().id == ids[0])
    do('move right'); ok('move right', lambda: order() == [ids[1], ids[0], ids[2], ids[3]]); do('move left'); ok('move left', lambda: order() == ids)
    do('layout toggle splith splitv tabbed'); ok('wider: two thirds', lambda: near(focus().w, a['width'] * 2 / 3, 30)); shot('scroll-mixed')
    do('exec ~/.config/sway/bin/do max'); ok('full width', lambda: near(focus().w, a['width'])); do('exec ~/.config/sway/bin/do max'); ok('and back', lambda: near(focus().w, a['width'] * 2 / 3, 30))
    do('resize shrink width 100 px'); ok('narrower', lambda: near(focus().w, a['width'] * 2 / 3 - 103, 30))
    do('stack move right'); ok('stacked', lambda: near(focus().h, a['height'] / 2, 30) and sum(near(w.x, focus().x, 2) for w in wins()) == 2); shot('scroll-stack')
    do('focus up'); ok('focus up in the stack', lambda: focus().id == ids[1]); do('focus down'); do('stack move left'); ok('out of the stack', lambda: order() == ids)
    w = focus().w; do('floating toggle'); ok('out of the strip', lambda: focus().id == ids[0] and not focus().marks); do('focus left'); ok('focus back in the strip', lambda: focus().id != ids[0])
    msg(f'[con_id={ids[0]}] focus'); do('floating toggle'); ok('back in the strip', lambda: focus().id == ids[0] and any('_nd_' in m for m in focus().marks) and near(focus().h, a['height']))
    do('focus right'); x = focus().id; msg('kill'); ok('closing keeps a window in view', lambda: len(wins()) == 3 and focus().x >= a['x'] and focus().x + focus().w <= a['x'] + a['width'] + 2)
    term(); ok('a new window joins beside the last one', lambda: len(wins()) == 4 and focus().floating and near(focus().h, a['height']) and focus().x >= a['x'])
    msg('fullscreen toggle'); ok('full screen', lambda: focus().w == 1920); msg('fullscreen toggle'); ok('and back', lambda: near(focus().h, a['height']) and near(focus().w, (a['width'] - 10) / 2))
    i = focus().id; msg('move container to workspace number 2'); ok('moved to a tiling workspace it tiles', lambda: any(w.id == i and w.ws == '2' and not w.floating and not w.marks for w in wins()))
    msg('workspace number 2'); msg('move container to workspace number 1'); msg('workspace number 1'); ok('and comes back as a column', lambda: any(w.id == i and w.floating and near(w.h, a['height']) for w in wins('1')))
    for k in '5', '1', '5', '1': msg(f'workspace number {k}')
    ok('switching away and back keeps the strip', lambda: len(wins('1')) == 4 and all(near(w.h, a['height']) for w in wins('1')))
    tick('tile'); ok('back to tiles', lambda: all(not w.floating and not w.marks and w.border == 'pixel' for w in wins('1')) and mode() == 'tile'); shot('tile')
    ok('tiles split both ways', lambda: len({w.y for w in wins('1')}) > 1 and all(w.x >= a['x'] and w.x + w.w <= a['x'] + a['width'] for w in wins('1')))
def loose():
    term(3); a = area('1'); a['height'] -= 66; tick('float'); ok('bar says float', lambda: mode() == 'float')
    inside = lambda w: w.x >= a['x'] and w.y >= a['y'] and w.x + w.w <= a['x'] + a['width'] and w.y + w.h <= a['y'] + a['height']
    ok('all float, inside the screen, with title bars', lambda: all(w.floating and inside(w) and w.border == 'normal' for w in wins())); shot('float')
    ok('not on top of each other', lambda: len({(w.x, w.y) for w in wins()}) == 3); now = focus()
    do('move left'); ok('left half', lambda: near(focus().x, a['x'], 2) and near(focus().w, a['width'] / 2) and near(focus().h, a['height'])); shot('float-half')
    do('move right'); ok('right half', lambda: near(focus().x + focus().w, a['x'] + a['width']) and near(focus().w, a['width'] / 2))
    do('move up'); ok('fills the screen', lambda: near(focus().w, a['width'])); do('move down'); ok('restored', lambda: near(focus().w, now.w) and near(focus().x, now.x) and near(focus().h, now.h))
    do('exec ~/.config/sway/bin/do max'); ok('max', lambda: near(focus().w, a['width'])); do('exec ~/.config/sway/bin/do max'); ok('max again restores', lambda: near(focus().w, now.w) and near(focus().x, now.x))
    seen = set()
    for _ in range(3): do('focus next'); seen.add(focus().id)
    ok('next window goes round', lambda: len(seen) == 3)
    msg('move absolute position 300 px 200 px'); i = focus().id; tick('scroll'); ok('scroll: no title bars', lambda: all(w.border == 'pixel' and near(w.h, a['height'] + 66) for w in wins()))
    tick('float'); ok('float again: same place', lambda: any(w.id == i and near(w.x, 300, 4) and near(w.y, 200, 4) for w in wins()))
    term(); ok('a new window floats', lambda: len(wins()) == 4 and focus().floating and inside(focus()) and focus().border == 'normal')
    tick('tile'); ok('back to tiles', lambda: all(not w.floating and w.border == 'pixel' and not w.marks for w in wins()))
def pointer():
    """A virtual mouse: press(x, y) clicks, hand(...) moves and holds."""
    mouse = subprocess.Popen(['/usr/bin/python3', REPO + '/tests/virtual-mouse.py'], stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, text=True); time.sleep(1.5)
    def hand(*lines):
        for l in lines: mouse.stdin.write(l + '\n'); mouse.stdin.flush(); time.sleep(.1)
    def press(x, y=22, b='button1', wait=.75):
        msg('-q', f'seat - cursor set {x} {y}'); time.sleep(.15); msg('-q', f'seat - cursor press {b}'); msg('-q', f'seat - cursor release {b}'); time.sleep(wait)
    return press, hand
def buttons():
    press, hand = pointer(); term(3); a = area('1'); tick('float'); time.sleep(1.2); shot('buttons')
    get = lambda i: next((w for w in wins() if w.id == i), None); spot = lambda w, k: (w.x + w.w - (16, 38, 60)[k], w.y + 13)
    w = focus(); msg('-q', 'seat - cursor set %d %d' % spot(w, 0)); shot('buttons-hover')
    press(*spot(w, 1)); ok('maximise button', lambda: near(get(w.id).w, a['width']) and near(get(w.id).h, a['height'] - 66)); time.sleep(.4); shot('buttons-max')
    press(*spot(get(w.id), 1)); ok('and restore', lambda: near(get(w.id).w, w.w) and near(get(w.id).x, w.x, 4))
    msg('-q', f'seat - cursor set {w.x + 100} {w.y + 12}'); time.sleep(.1); hand('down', 'by -40 -30', 'by -40 -30', 'up'); m = get(w.id); ok('dragged', lambda: m.x < w.x - 60); time.sleep(.5)
    press(*spot(m, 2)); ok('minimise button, after a drag', lambda: get(w.id).ws == '__i3_scratch'); shot('dock-minimised')
    names = lambda: [v.id for v in wins()]
    k = len(wins()); v = focus(); press(*spot(v, 0)); ok('close button', lambda: get(v.id) is None and len(wins()) == k - 1)
    tick(f'open {w.id}'); ok('back where it was', lambda: near(get(w.id).x, m.x, 4) and near(get(w.id).y, m.y, 4) and get(w.id).focused and get(w.id).border == 'normal')
    time.sleep(1); u = next(x for x in wins() if x.id != w.id); msg(f'[con_id={u.id}] resize set width 700 px height 500 px, move absolute position 300 px 300 px'); msg(f'[con_id={w.id}] resize set width 900 px height 600 px, move absolute position 280 px 280 px'); time.sleep(.6)
    press(*spot(get(u.id), 0)); ok('a covered button cannot be clicked', lambda: get(u.id) is not None)
    msg(f'[con_id={w.id}] title_format x'); tick('min %d' % w.id); tick('tile'); tick(f'open {w.id}'); ok('restored on a tiling workspace it tiles', lambda: not get(w.id).floating and get(w.id).border == 'pixel' and not get(w.id).marks)
def dock():
    press, hand = pointer(); term(2); msg('workspace number 2')
    app = '''import gi; gi.require_version("Gtk", "3.0"); from gi.repository import Gtk, GLib
GLib.set_prgname("org.gnome.Nautilus"); w = Gtk.Window(title="Files, $HOME & more; 100%"); w.show_all(); Gtk.main()'''
    subprocess.Popen(['/usr/bin/python3', '-c', app], stderr=subprocess.DEVNULL); ok('third window', lambda: len(wins()) == 3); g = next(w for w in wins() if w.ws == '2').id
    layers = lambda: subprocess.run(['pgrep', '-f', 'bin/float-ui'], capture_output=True).returncode == 0
    ok('no dock while tiling', lambda: not layers()); tick('float'); ok('dock starts', layers); time.sleep(1.5); shot('dock')
    # two apps, a line and "All apps": 52 px each, in the middle
    x = lambda k: 960 + (k - 1) * 56 + (-5 if k < 2 else 5); y = 1080 - 40
    press(x(0)); ok('click on the bar still works', lambda: True)
    press(x(0), y); ok('an app on another workspace: goes there', lambda: focus() and focus().ws == '1' and focus().id != g)
    msg('workspace number 2'); time.sleep(.5); press(x(1), y); ok('the focused app: minimised', lambda: wins('__i3_scratch')); shot('dock-away')
    press(x(1), y); ok('again: back', lambda: focus() and focus().id == g and focus().ws == '2')
    press(x(1), y, 'button3'); shot('dock-menu'); press(400, 400)
    press(x(2), y, wait=1.5); ok('all apps opens the drawer', lambda: subprocess.run(['pgrep', '-f', 'bin/drawer'], capture_output=True).returncode == 0); shot('dock-drawer'); subprocess.run(['pkill', '-f', 'bin/drawer']); time.sleep(.4)
    tick('tile'); time.sleep(.5); shot('dock-gone')
    p = subprocess.run(['pgrep', '-f', 'bin/float-ui'], capture_output=True, text=True).stdout.split(); ok('one dock program', lambda: len(p) == 1)
    msg('reload'); time.sleep(2.5); ok('it ends with the helper', lambda: not layers())
def click():
    press, hand = pointer()
    here = lambda: next(w['name'] for w in json.loads(msg('-r', '-t', 'get_workspaces')) if w['focused'])
    term(2); shot('bar-tile')
    for want in 'scroll', 'float', 'tile', 'scroll': press(57); ok(f'click on the current number: {want}', lambda: mode() == want and here() == '1')
    shot('bar-scroll'); press(86); ok('click on another number only goes there', lambda: here() == '2' and mode() == 'tile'); press(86); ok('second click changes it', lambda: mode() == 'scroll' and here() == '2')
    press(57); ok('each number remembers its own', lambda: here() == '1' and mode() == 'scroll'); press(203); ok('click on the layout button', lambda: mode() == 'float'); shot('bar-float')
    w = focus(); msg('-q', f'seat - cursor set {w.x + 100} {w.y + 12}'); time.sleep(.1); hand('down', 'by 30 20', 'by 30 20', 'up')
    shot('float-drag'); ok('drag by the title bar', lambda: any(v.id == w.id and near(v.x, w.x + 60, 12) and near(v.y, w.y + 40, 12) for v in wins()))
def monitors():
    msg('create_output'); msg('output HEADLESS-2 resolution 1920x1080 position 1920 0'); msg('output HEADLESS-1 position 0 0'); time.sleep(.5)
    msg('workspace number 7'); msg('move workspace to output HEADLESS-2'); msg('focus output HEADLESS-2'); term(); msg('focus output HEADLESS-1'); msg('workspace number 1'); term(5); tick('scroll')
    def fine(): return all(w.x + w.w <= 1920 or w.y >= 1080 or w.y + w.h <= 0 for w in wins('1')) and len(wins('1')) == 5
    ok('strip stays off the other monitor', fine)
    for k in range(4): do('focus left'); ok(f'still, scrolled {k + 1}', fine)
    ok('no window changed monitor', lambda: len(wins('7')) == 1); ok('first column', lambda: focus() and focus().ws == '1' and near(focus().x, area('1')['x'], 2))
    do('focus left'); ok('no wrap to the other monitor', lambda: focus().ws == '1')
    for _ in range(5): do('focus right')
    ok('past the last column: the other monitor', lambda: focus().ws == '7'); msg('focus output HEADLESS-1'); do('move right'); ok('a window moves there and tiles', lambda: len(wins('7')) == 2 and all(not w.floating for w in wins('7')))
    msg('focus output HEADLESS-2'); tick('scroll'); term(3); ok('strip on the right monitor', lambda: len(wins('7')) == 5 and all(w.x >= 1920 or w.y >= 1080 for w in wins('7')))
def motion_right(): motion('HEADLESS-1', '1')
def motion_left(): motion('HEADLESS-2', '7')
def motion(out, ws):
    """Follow the windows while the strip scrolls, beside a second monitor."""
    msg('create_output'); msg('output HEADLESS-2 resolution 1680x1050 position 1920 0'); msg('output HEADLESS-1 position 0 0'); time.sleep(.5)
    msg('focus output ' + out)
    if ws == '7': msg('workspace number 7'); msg('move workspace to output HEADLESS-2'); msg('focus output HEADLESS-2')
    term(5); tick('scroll'); time.sleep(.8); a = area(ws); o = (0, 1920, 1080) if ws == '1' else (1920, 3600, 1050); times = []; strange = []; late = []
    for way in ['left'] * 4 + ['right'] * 4:
        was = focus().id; begun = time.time(); msg('-q', '-t', 'send_tick', 'layout run focus ' + way); shown = done = None; last = None
        while time.time() < begun + max(.25, (done or 0) + .15):
            now = wins(ws); t = time.time() - begun; spot = [(w.id, w.x, w.y) for w in now]
            if spot != last: last = spot; done = t
            for w in now:
                if w.y != a['y'] and w.y < o[2]: strange.append((way, round(t, 3), w.id, w.x, w.y))      # neither in the strip nor put away
                if w.y < o[2] and (w.x < o[0] and ws == '7' or w.x + w.w > o[1] and ws == '1'): strange.append(('other monitor', w.id, w.x, w.y))
                if w.focused and w.id != was and shown is None and w.y == a['y'] and o[0] <= w.x + w.w / 2 <= o[1]: shown = t
        times.append(done); late.append(shown or 9)
    ok(f'{out}: windows only move along the strip', lambda: not strange, lambda: strange[:6])
    ok(f'{out}: in place within 0.15 s', lambda: max(times) < .15, lambda: [round(t, 3) for t in times]); ok(f'{out}: the next column shows within 0.08 s', lambda: max(late) < .08, lambda: [round(t, 3) for t in late])
    do('layout toggle splith splitv tabbed'); do('focus left'); do('focus left')
    ok(f'{out}: mixed widths line up with the shared edge', lambda: any(abs(w.x + w.w - a['x'] - a['width'] if ws == '1' else w.x - a['x']) < 2 and w.y == a['y'] for w in wins(ws)))
    do('focus right'); do('focus right'); [do('layout toggle splith splitv tabbed') for _ in range(3)]; do('focus left'); seen = []
    for _ in range(5): x = min(wins(ws), key=lambda w: abs(w.x - a['x']) + abs(w.y - a['y'])); msg(f'[con_id={x.id}] focus'); do('strip left'); time.sleep(.15); seen.append(focus().id)
    ok(f'{out}: the wheel reaches the start although the mouse takes the focus', lambda: focus().id == min(w.id for w in wins(ws)), lambda: seen)
    ok(f'{out}: every column has the same height and gap', lambda: all(w.h == a['height'] and w.w in (a['width'] // 2 - 5, a['width'] // 2 - 4) for w in wins(ws)))
def restart():
    home = os.path.expanduser('~/.config/sway/bin/layouts'); pid = lambda: subprocess.run(['pgrep', '-f', '^/usr/bin/python3 ' + home], capture_output=True, text=True).stdout.split()
    term(4); a = area('1'); tick('scroll'); do('move left'); do('layout toggle splith splitv tabbed'); ids = order(); wide = {w.id: w.w for w in wins()}; p = pid()
    msg('reload'); ok('one new helper after a reload', lambda: len(pid()) == 1 and pid() != p); ok('same strip after a reload', lambda: order() == ids and all(near(w.w, wide[w.id]) and near(w.h, a['height']) for w in wins()))
    subprocess.run(['pkill', '-USR1', '-x', 'waybar']); ok('columns grow when the bar is hidden', lambda: all(w.h > a['height'] + 20 for w in wins())); subprocess.run(['pkill', '-USR1', '-x', 'waybar']); ok('and shrink again', lambda: all(near(w.h, a['height'], 1) and w.y == a['y'] for w in wins()))
    p = pid(); os.kill(int(p[0]), signal.SIGKILL); ok('it comes back after a crash', lambda: pid() and pid() != p); time.sleep(.5); do('focus left'); ok('and still works', lambda: order() == ids and len(wins()) == 4)
    ok('one tail for the bar', lambda: subprocess.run(['ps', '-eo', 'stat,comm'], capture_output=True, text=True).stdout.count('S    tail') == 1)
    if not shutil.which('wtype'): print('skip  real keys (no wtype)'); return
    hold = subprocess.Popen(['wtype', '-k', 'Shift_L', '-s', '95000']); time.sleep(.4)
    def key(*k): subprocess.run(['wtype', *[x for m in k[:-1] for x in ('-M', m)], '-k', k[-1], *[x for m in k[:-1] for x in ('-m', m)]]); time.sleep(.3)
    msg(f'[con_id={ids[0]}] focus'); time.sleep(.4); key('logo', 'Right'); ok('key: Super+Right', lambda: focus().id == ids[1]); key('logo', 'shift', 'Right'); ok('key: Super+Shift+Right', lambda: order().index(ids[1]) == 2)
    key('logo', 'shift', 'l'); ok('key: Super+Shift+L', lambda: mode() == 'float'); key('logo', 'shift', 'l'); ok('key: Super+Shift+L', lambda: mode() == 'tile')
    msg('workspace number 3'); term(2); i = focus().id; key('logo', 'Left'); ok('key: Super+Left when tiling', lambda: focus().id != i); key('logo', 't'); ok('key: Super+T when tiling', lambda: focus().floating); hold.kill()
def apps():
    """GTK apps draw their own title bar."""
    app = '''import gi; gi.require_version("Gtk", "3.0"); from gi.repository import Gtk
w = Gtk.Window(default_width=500, default_height=400); h = Gtk.HeaderBar(title="App", show_close_button=True); w.set_titlebar(h); w.show_all(); Gtk.main()'''
    subprocess.Popen(['/usr/bin/python3', '-c', app], stderr=subprocess.DEVNULL); term(1); ok('two windows', lambda: len(wins()) == 2); get = lambda: next(w for w in wins() if w.name == 'App')
    tick('float'); ok('title bar with buttons', lambda: get().floating and get().border == 'normal'); shot('gtk-float'); tick('scroll'); ok('coloured border in a strip', lambda: get().border == 'pixel'); shot('gtk-scroll')
    tick('float'); ok('title bar again', lambda: get().border == 'normal'); tick('tile'); ok('tiles', lambda: not get().floating and not get().marks)
TESTS = {f.__name__: f for f in (scroll, loose, click, buttons, dock, monitors, motion_right, motion_left, restart, apps)}

def session(name):
    """Start a private Sway for one scenario."""
    d = tempfile.mkdtemp(prefix='nd-'); home, run = d + '/home', d + '/run'; os.makedirs(home + '/.config'); os.makedirs(run, 0o700); os.makedirs(home + '/.local/share/icons')
    shutil.copytree(REPO + '/config/sway', home + '/.config/sway'); os.symlink(REPO + '/icons/TokyoNight-Sway', home + '/.local/share/icons/TokyoNight-Sway')
    with open(home + '/.config/sway/local.conf', 'w') as f: f.write('output HEADLESS-1 resolution 1920x1080\n')
    shutil.copytree(REPO + '/config/foot', home + '/.config/foot')
    f = home + '/.config/foot/foot.ini'
    if subprocess.run(['foot', '--check-config', '-c', f], capture_output=True).returncode: subprocess.run(['sed', '-i', '-e', 's/^cursor=/color=/', '-e', 's/^\\[colors-dark\\]/[cursor]/', '-e', '/^color=/a [colors]', f])
    s = home + '/.config/sway/bin/session'; text = open(s).read().replace('for agent in lxpolkit', 'for agent in'); open(s, 'w').write(text)
    s = home + '/.config/sway/bin/do'; text = open(s).read().replace("$c/bin/layouts >/dev/null 2>&1", f"$c/bin/layouts >>{OUT}/{name}-helper.log 2>&1"); open(s, 'w').write(text)      # its error window would get in the way
    env = {k: v for k, v in os.environ.items() if k not in ('WAYLAND_DISPLAY', 'DISPLAY', 'SWAYSOCK', 'DBUS_SESSION_BUS_ADDRESS')}
    env.update(HOME=home, XDG_RUNTIME_DIR=run, XDG_STATE_HOME=home + '/state', XDG_CONFIG_HOME=home + '/.config', WLR_BACKENDS='headless', WLR_RENDERER='pixman', WLR_LIBINPUT_NO_DEVICES='1', XDG_CURRENT_DESKTOP='sway', OUT=OUT)
    inner = f'''sway >{OUT}/{name}-sway.log 2>&1 & s=$!; for i in $(seq 100); do sleep .05; SWAYSOCK=$(ls $XDG_RUNTIME_DIR/sway-ipc.* 2>/dev/null) && break; done; export SWAYSOCK
for i in $(seq 100); do [ -s $XDG_RUNTIME_DIR/nodots-layout ] && break; sleep .05; done; export WAYLAND_DISPLAY=$(cd $XDG_RUNTIME_DIR; ls -d wayland-? | head -1); sleep 1
/usr/bin/python3 {os.path.abspath(__file__)} --inside {name}; r=$?; swaymsg exit >/dev/null 2>&1; exit $r'''
    # its own process list, because the desktop's scripts stop programs by name
    wrap = ['unshare', '--pid', '--fork', '--mount-proc', '--kill-child'] if os.getuid() == 0 else ['unshare', '--user', '--map-current-user', '--pid', '--fork', '--mount-proc', '--kill-child']
    return d, subprocess.Popen([*wrap, 'timeout', '55', 'dbus-run-session', 'bash', '-c', inner], env=env, stdout=subprocess.PIPE, stderr=open(f'{OUT}/{name}-errors.log', 'w'), text=True)
if sys.argv[1:2] == ['--inside']: TESTS[sys.argv[2]](); sys.exit(bad)
os.makedirs(OUT, exist_ok=True); jobs = [(n, *session(n)) for n in sys.argv[1:] or TESTS]; fail = 0
for n, d, p in jobs: out = p.communicate()[0]; crash = 'Traceback' in open(f'{OUT}/{n}-helper.log').read(); print(f'== {n}\n{out}' + ('FAIL  a helper crashed\n' if crash else ''), end=''); fail |= crash; fail |= p.returncode != 0; shutil.rmtree(d, ignore_errors=True)
sys.exit(fail)
