"""Small, quick movement shared by the drawer and the dropdowns. "do animations" switches it on and off."""
import os
import cairo
from gi.repository import GLib, GtkLayerShell as Layer
STATE = os.environ.get('XDG_STATE_HOME') or os.path.expanduser('~/.local/state')
ON = not os.path.exists(STATE + '/sway/no-animations')
IN, OUT = 170, 110   # milliseconds

def tween(widget, ms, step, done=None):
    """Call step(0..1) on every frame. A slow frame delays the movement instead of skipping part of it."""
    s = {'t': 0, 'last': None}
    def tick(_, clock):
        now = clock.get_frame_time() / 1000
        if s['last'] is not None: s['t'] += min(now - s['last'], 34)
        s['last'] = now; x = min(1, s['t'] / ms); step(1 - (1 - x) ** 3)
        if x < 1: return True
        if done: done()
        return False
    return widget.add_tick_callback(tick)

class Motion:
    """For a full-screen layer window: "part" fades and slides in; close() plays it backwards."""
    def animate(self, part, slide):
        self.part, self.slide, self.shown, self.closing, self.ticker = part, slide, 1, False, 0
        GLib.unix_signal_add(GLib.PRIORITY_DEFAULT, 15, lambda: self.close() or False)   # the shortcut closes it with SIGTERM
        if ON: self.shown = 0; self.connect('draw', self.paint); self.ticker = tween(self, IN, self.show_part, self.settle)
    def settle(self): self.ticker = 0
    def show_part(self, p): self.shown = p; a = self.part.get_allocation(); m = abs(self.slide) + 2; self.queue_draw_area(a.x - 2, a.y - m, a.width + 4, a.height + 2 * m)
    def paint(self, _, cr):
        if self.shown >= 1: return False
        cr.push_group(); cr.translate(0, self.slide * (1 - self.shown)); self.propagate_draw(self.part, cr)
        cr.pop_group_to_source(); cr.set_operator(cairo.OPERATOR_SOURCE); cr.paint_with_alpha(self.shown); return True
    def close(self):
        if self.closing: return
        self.closing = True
        if not ON or not self.get_mapped(): self.destroy(); return
        # Give keyboard and mouse back at once; only the picture lingers.
        Layer.set_keyboard_mode(self, Layer.KeyboardMode.NONE); self.input_shape_combine_region(cairo.Region())
        if self.ticker: self.remove_tick_callback(self.ticker)
        start = self.shown; tween(self, OUT, lambda p: self.show_part(start * (1 - p)), self.destroy)
        GLib.timeout_add(500, lambda: self.destroy() or False)   # in case the screen is off and no frames come
