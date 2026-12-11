"""Tira o fundo branco do logo (só o branco ligado à borda, para não furar o cromado das letras) -> assets/logo.png"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from collections import deque
im = Image.open('assets/frames/logo.jpg').convert('RGB')
im = im.resize((1920, round(1920 * im.height / im.width)), Image.LANCZOS)
a = np.asarray(im).astype(np.int16)
w, h = im.size
# "branco": claro e pouco saturado
cand = (a.min(2) > 200) & ((a.max(2) - a.min(2)) < 40)
bg = np.zeros_like(cand)
q = deque()
for x in range(w):
    for y in (0, h - 1):
        if cand[y, x] and not bg[y, x]: bg[y, x] = True; q.append((y, x))
for y in range(h):
    for x in (0, w - 1):
        if cand[y, x] and not bg[y, x]: bg[y, x] = True; q.append((y, x))
# BFS em numpy por camadas (rápido)
front = bg.copy()
while front.any():
    n = np.zeros_like(front)
    n[1:] |= front[:-1]; n[:-1] |= front[1:]; n[:, 1:] |= front[:, :-1]; n[:, :-1] |= front[:, 1:]
    front = n & cand & ~bg
    bg |= front
# ilhas brancas pequenas entre os riscos também viram fundo (fora das letras): branco com área enorme já saiu;
alpha = Image.fromarray(np.where(bg, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
# os riscos pretos vão sumindo para as bordas (não encostam na mosca)
yy, xx = np.mgrid[0:h, 0:w]
d = np.sqrt(((xx - w / 2) / (w * 0.5)) ** 2 + ((yy - h * 0.5) / (h * 0.5)) ** 2)
fade = np.clip((1.32 - d) / 0.18, 0, 1)
al = np.asarray(alpha).astype(np.float32) * fade
out = im.convert('RGBA'); out.putalpha(Image.fromarray(al.astype(np.uint8)))
out.save('assets/logo.png')
chk = Image.new('RGBA', out.size, (40, 90, 40, 255)); chk.alpha_composite(out); chk.convert('RGB').save('/tmp/claude-0/-home-user-reparticao-goat-fotos/6eb0cf51-5082-5366-9794-79cbe3d58eab/scratchpad/logo_chk.jpg', quality=85)
print(out.size)
