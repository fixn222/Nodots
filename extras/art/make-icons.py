#!/usr/bin/python3
"""Draw the Tokyo Night menu icons (tn-*) from Nerd Font glyphs.  Usage: make-icons.py <icons folder>
Each icon is a tinted tile; "-on" is the filled version used for toggles that are switched on."""
import os, sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen
F = '/usr/local/share/fonts/JetBrainsMonoNerd/JetBrainsMonoNerdFont-Regular.ttf'
B, P, C, G, Y, O, R, T = '#7aa2f7 #bb9af7 #7dcfff #9ece6a #e0af68 #ff9e64 #f7768e #73daca'.split()
ICONS = {  # name: (glyph, colour)
 'apps': ('apps', B), 'appearance': ('palette', P), 'capture': ('camera', C), 'toggle': ('toggle_switch', G),
 'hardware': ('tune', Y), 'keys': ('keyboard', O), 'system': ('power', R),
 'wallpaper': ('image', P), 'scale': ('monitor', B), 'opacity': ('opacity', C), 'edit': ('file_edit', Y), 'reload': ('refresh', G),
 'shot': ('crop', C), 'shot-full': ('monitor_screenshot', B), 'record': ('record_rec', R), 'ocr': ('text_recognition', G), 'color': ('eyedropper', P),
 'nightlight': ('weather_night', Y), 'idle': ('timer_lock', B), 'dnd': ('bell_off', R), 'bar': ('dock_top', P), 'animations': ('animation_play', P), 'laptop': ('laptop', C),
 'audio': ('volume_high', G), 'bluetooth': ('bluetooth', B), 'bluetooth-off': ('bluetooth_off', R), 'network': ('wifi', C),
 'power': ('speedometer', Y), 'kbdlight': ('keyboard', O),
 'lock': ('lock', B), 'suspend': ('power_sleep', P), 'logout': ('logout', Y), 'reboot': ('restart', G), 'shutdown': ('power', R),
 'clipboard': ('clipboard_text', B), 'image': ('image', P), 'add': ('plus', G), 'saver': ('leaf', G), 'balanced': ('scale_balance', B), 'performance': ('rocket_launch', R),
 'audio-off': ('volume_off', R), 'mic': ('microphone', P), 'mic-off': ('microphone_off', R), 'speaker': ('speaker', G), 'headphones': ('headphones', C),
 'agents': ('robot', P), 'cube': ('cube_outline', C), 'shader': ('creation', P), 'model': ('shape', O), 'ui': ('view_dashboard', B), 'web': ('web', C),
 'stack': ('layers', G), 'api': ('api', Y), 'review': ('magnify', B), 'bug': ('bug', R), 'test': ('test_tube', G), 'docs': ('book_open_variant', T), 'theme': ('format_paint', P), 'project': ('folder', B),
 'layout-tile': ('view_dashboard', B), 'layout-scroll': ('view_carousel', C), 'layout-float': ('window_restore', P),
 'time': ('clock', B), 'battery': ('battery', G), 'weather': ('weather_partly_cloudy', C), 'reminder': ('alarm', O),
 'windows': ('window_restore', B), 'workspaces': ('view_grid', P), 'media': ('music', G), 'notify': ('bell', Y), 'info': ('information', B),
 'cat-all': ('apps', B), 'cat-internet': ('web', C), 'cat-development': ('code_tags', G), 'cat-office': ('file_document', Y), 'cat-graphics': ('brush', P),
 'cat-media': ('play_circle', R), 'cat-system': ('monitor_dashboard', O), 'cat-settings': ('cog', B), 'cat-utilities': ('toolbox', T),
}
root = os.path.join(sys.argv[1], 'TokyoNight-Sway'); out = root + '/scalable/apps'; os.makedirs(out, exist_ok=True)
font = TTFont(F); gs = font.getGlyphSet(); names = {v: v for v in font.getBestCmap().values()}
missing = [v[0] for v in ICONS.values() if 'md-' + v[0] not in names]
if missing: sys.exit('no such glyph: ' + ' '.join(missing))
for name, (glyph, col) in ICONS.items():
    g = gs['md-' + glyph]; b = BoundsPen(gs); g.draw(b); x0, y0, x1, y1 = b.bounds
    s = 26 / max(x1 - x0, y1 - y0); p = SVGPathPen(gs, lambda v: '%.2f' % v)
    g.draw(TransformPen(p, (s, 0, 0, -s, 24 - s * (x0 + x1) / 2, 24 + s * (y0 + y1) / 2)))
    for suffix, tile, op, ink in (('', col, .16, col), ('-on', col, 1, '#1a1b26')):
        open(f'{out}/tn-{name}{suffix}.svg', 'w').write(
          f'<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 48 48"><rect x="2" y="2" width="44" height="44" rx="12" '
          f'fill="{tile}" fill-opacity="{op}"/><path fill="{ink}" d="{p.getCommands()}"/></svg>\n')
open(root + '/index.theme', 'w').write('[Icon Theme]\nName=TokyoNight-Sway\nComment=Menu icons over Papirus\nInherits=Papirus-Dark,Adwaita,hicolor\n'
  'Directories=scalable/apps,scalable/places\n\n[scalable/apps]\nSize=48\nMinSize=8\nMaxSize=512\nType=Scalable\nContext=Applications\n'
  '\n[scalable/places]\nSize=64\nMinSize=8\nMaxSize=512\nType=Scalable\nContext=Places\n')
print(len(ICONS), 'icons')
