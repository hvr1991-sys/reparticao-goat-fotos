#!/usr/bin/env python3
"""Bola amarela desenhada em 3D (desenho próprio, sem marca): 24 posições de giro -> assets/img/bola.png (6x4 quadros de 320 px)."""
import numpy as np
from PIL import Image
N, SS = 320, 2; n = N * SS; rng = np.random.default_rng(7); ph = (1 + 5 ** .5) / 2
V = np.array([[0, a, b * ph] for a in (1, -1) for b in (1, -1)]); V = np.vstack([V, V[:, [2, 0, 1]], V[:, [1, 2, 0]]]) / np.sqrt(1 + ph * ph)
y, x = np.mgrid[0:n, 0:n]; x = (x + .5) / n * 2 - 1; y = -((y + .5) / n * 2 - 1); r = np.hypot(x, y) / .985; ok = r < 1; z = np.sqrt(np.clip(1 - r * r, 0, 1)); P = np.stack([x / .985, y / .985, z], -1)
sm = lambda a, b, v: np.clip((v - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((v - a) / (b - a), 0, 1))
def gira():
    q = rng.normal(size=4); w, a, b, c = q / np.linalg.norm(q)
    return np.array([[1-2*(b*b+c*c), 2*(a*b-c*w), 2*(a*c+b*w)], [2*(a*b+c*w), 1-2*(a*a+c*c), 2*(b*c-a*w)], [2*(a*c-b*w), 2*(b*c+a*w), 1-2*(a*a+b*b)]])
def quadro():
    p = P @ gira(); d = p @ V.T; o = np.argsort(-d, -1); k = o[..., 0]; d1 = np.take_along_axis(d, o[..., :1], -1)[..., 0]; d2 = np.take_along_axis(d, o[..., 1:2], -1)[..., 0]
    v = V[k]; e = np.broadcast_to(np.array([.31, .77, .55]), v.shape) + np.roll(V, 1, 0)[k] * .5; e = e - (e * v).sum(-1, keepdims=True) * v; e /= np.linalg.norm(e, axis=-1, keepdims=True); g = np.cross(v, e); u, t = (p * e).sum(-1), (p * g).sum(-1)
    am, la, ro = np.array([250, 212, 20.]), np.array([255, 92, 40.]), np.array([52, 26, 128.]); cor = np.broadcast_to(am, p.shape).copy()
    def pinta(m, c): cor[:] = cor * (1 - m[..., None]) + c * m[..., None]
    par = k % 3 == 0; faixa = np.abs(((u + t * .55) / .15) % 1 - .5); barra = sm(.27, .23, faixa) * sm(.21, .19, np.abs(t)) * sm(.40, .37, np.abs(u))
    borda = sm(.36, .32, faixa) * sm(.25, .23, np.abs(t)) * sm(.43, .40, np.abs(u)); pinta(borda * ~par, la); pinta(barra * ~par, ro)
    pinta(sm(.30, .28, np.maximum(np.abs(u), np.abs(t + u * .3))) * par, la); pinta(sm(.06, .045, np.abs(t - u * u * 1.6 + .05)) * sm(.2, .18, np.abs(u)) * par, ro)
    cor *= (1 - .5 * sm(.022, .004, d1 - d2))[..., None]                                       # costura
    sul = np.sin((t + .12 * np.sin(u * 9)) * 75); cor *= (1 + .07 * sul)[..., None]              # sulcos
    L = np.array([-.35, .75, .56]); L /= np.linalg.norm(L); dif = np.clip(P @ L, 0, 1); luz = .62 + .52 * dif; luz *= .78 + .22 * z ** .5
    esp = np.clip(P @ ((L + [0, 0, 1]) / np.linalg.norm(L + [0, 0, 1])), 0, 1) ** 38 * .38
    c = np.clip(cor * luz[..., None] + 255 * esp[..., None], 0, 255); a = sm(1.0, .985, r) * 255
    return Image.fromarray(np.dstack([c, a]).astype("uint8"), "RGBA").resize((N, N), Image.LANCZOS)
im = Image.new("RGBA", (N * 6, N * 4))
for i in range(24): im.paste(quadro(), (i % 6 * N, i // 6 * N))
im.save("assets/img/bola.png")
