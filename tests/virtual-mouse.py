"""Keeps a virtual mouse plugged in, so that a screenless Sway offers a pointer. swaymsg "seat - cursor ..." then works.
Also reads "by <dx> <dy>", "down" and "up" from its input."""
import os, socket, struct, sys
s = socket.socket(socket.AF_UNIX); s.connect(os.path.join(os.environ['XDG_RUNTIME_DIR'], os.environ['WAYLAND_DISPLAY']))
def req(obj, op, body=b''): s.sendall(struct.pack('<II', obj, (8 + len(body)) << 16 | op) + body)
req(1, 1, struct.pack('<I', 2)); req(1, 0, struct.pack('<I', 3))      # registry = 2, sync = 3
buf = b''; found = None; done = False
while not done:
    buf += s.recv(65536)
    while len(buf) >= 8:
        obj, x = struct.unpack('<II', buf[:8]); size = x >> 16
        if len(buf) < size: break
        body, buf = buf[8:size], buf[size:]
        if obj == 2 and x & 0xffff == 0:
            name, n = struct.unpack('<II', body[:8]); iface = body[8:8 + n - 1]; ver = struct.unpack('<I', body[-4:])[0]
            if iface == b'zwlr_virtual_pointer_manager_v1': found = (name, body[4:-4], ver)
        elif obj == 3: done = True
name, iface, ver = found
req(2, 0, struct.pack('<I', name) + iface + struct.pack('<II', 1, 4)); req(4, 0, struct.pack('<II', 0, 5))
print('mouse ready', flush=True)
for t, line in enumerate(sys.stdin):
    w = line.split()
    if w[0] == 'by': req(5, 0, struct.pack('<Iii', t, int(w[1]) * 256, int(w[2]) * 256))
    else: req(5, 2, struct.pack('<III', t, 0x110, w[0] == 'down'))
    req(5, 4)
