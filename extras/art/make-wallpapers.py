#!/usr/bin/python3
"""Draw the colourful Tokyo Night wallpapers. Soft shapes on purpose: Sway cannot blur what is behind a see-through window."""
import sys, numpy as np
from PIL import Image
W, H = 1920, 1080; out = sys.argv[1]; r = np.random.default_rng(7)
y, x = np.mgrid[0:H, 0:W].astype(np.float32); u, v = x / W, y / H
c = lambda h: np.array([int(h[i:i+2], 16) for i in (0, 2, 4)], np.float32)
def grad(a, b, t): t = np.clip(t, 0, 1)[..., None]; return c(a) * (1 - t) + c(b) * t
def glow(img, cx, cy, sx, sy, h, k):
    m = np.exp(-(((u - cx) / sx) ** 2 + ((v - cy) / sy) ** 2))[..., None] * k; return img * (1 - m) + c(h) * m
def ridge(img, base, amp, freq, phase, h, edge):
    l = base + amp * (np.sin(u * freq + phase) + .45 * np.sin(u * freq * 2.3 + phase * 1.7) + .18 * np.sin(u * freq * 5.1 + phase))
    m = np.clip((v - l) * H / 1.5, 0, 1)[..., None]; fade = np.clip((v - l) * 5, 0, 1)[..., None]
    return img * (1 - m) + (c(edge) * (1 - fade) + c(h) * fade) * m
def stars(img, n, top):
    for _ in range(n):
        a, b = r.integers(1, W - 1), int(r.integers(1, int(H * top))); img[b, a] += (225 - img[b, a]) * r.uniform(.2, .8)
    return img
def save(img, n): Image.fromarray(np.clip(img + r.uniform(-.8, .8, img.shape), 0, 255).astype(np.uint8)).save(f'{out}/{n}.png', optimize=False)
# aurora
i = grad('14152a', '2b2f5c', v * 1.15)
for cx, h, k, w in ((.18, '7aa2f7', .55, .20), (.42, 'bb9af7', .60, .22), (.66, '73daca', .42, .18), (.88, '7dcfff', .42, .20)):
    band = .36 + .10 * np.sin(u * 5 + cx * 9)
    m = np.exp(-((u - cx) / w) ** 2 - ((v - band) / np.where(v < band, .26, .13)) ** 2)[..., None] * k; i = i * (1 - m) + c(h) * m
i = stars(i, 260, .55)
i = ridge(i, .70, .035, 5, .6, '262a52', '444b86'); i = ridge(i, .80, .035, 6.5, 2.4, '1c1f3d', '333868'); i = ridge(i, .90, .03, 8, 4.4, '13142a', '232649')
save(i, '0-aurora')
# dusk
i = grad('1f2147', '7a5c9e', v * 1.5); i = glow(i, .70, .58, .60, .30, 'f7768e', .60); i = glow(i, .70, .60, .30, .16, 'ff9e64', .65)
i = stars(i, 140, .3); d = np.hypot(x - .70 * W, y - .50 * H); m = np.clip(62 - d, 0, 1)[..., None]; i = i * (1 - m) + c('ffd9b0') * m
i = ridge(i, .64, .035, 4.5, 1.1, '4a3f78', '8a639c'); i = ridge(i, .75, .035, 6, 3.0, '2c2b58', '51478a'); i = ridge(i, .87, .035, 7.5, 5.2, '16172f', '2d2d5a')
save(i, '1-dusk')
# nebula
i = grad('16172b', '20244a', (u + v) / 2)
for a in ((.15, .25, .35, .40, '3d59a1', .75), (.80, .20, .35, .38, '9d7cd8', .65), (.55, .75, .45, .35, '2f7f95', .60), (.95, .90, .30, .35, 'c4527a', .55), (.05, .95, .30, .30, '7aa2f7', .45)): i = glow(i, *a)
save(i, '2-nebula')
