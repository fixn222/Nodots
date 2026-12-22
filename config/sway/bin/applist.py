"""The installed apps, sorted into groups. Shared by the app drawer and the main menu."""
import os
from gi.repository import Gio
C = os.path.expanduser('~/.config/sway')
GROUPS = ['Internet', 'Development', 'Office', 'Graphics', 'Media', 'System', 'Settings', 'Utilities']
RULES = [('Settings', {'Settings', 'DesktopSettings'}), ('System', {'System', 'TerminalEmulator', 'FileManager'}), ('Development', {'Development', 'TextEditor', 'IDE'}),
         ('Internet', {'Network', 'WebBrowser', 'Email', 'Chat', 'RemoteAccess'}), ('Office', {'Office', 'Calendar'}), ('Graphics', {'Graphics', 'Photography'}),
         ('Media', {'AudioVideo', 'Audio', 'Video'})]
def group(app):
    have = set((app.get_categories() or '').split(';'))
    return next((g for g, want in RULES if have & want), 'Utilities')
def apps():
    try: hidden = {l.strip() + '.desktop' for l in open(C + '/hidden-apps') if l.strip() and l[0] != '#'}
    except OSError: hidden = set()
    return sorted((a for a in Gio.AppInfo.get_all() if a.should_show() and a.get_id() not in hidden), key=lambda a: a.get_name().lower())
def launch(app):
    if app.get_boolean('Terminal'):
        cmd = [w for w in app.get_commandline().split() if not w.startswith('%')]
        os.execvp(C + '/bin/do', [C + '/bin/do', 'term'] + cmd)
    app.launch([], None)
