#!/usr/bin/env python3
"""assets/img/f-*.jpg -> assets/cor/: mesma claridade média em todas (troca a cada quadro não vira pisca-pisca) e cor viva, como na referência."""
import glob, os
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter
def f(p):
    im = Image.open(p).convert("RGB"); m = np.asarray(im.convert("L")).mean() / 255; g = float(np.clip(np.log(.38) / np.log(max(m, .02)), .62, 1.45))
    im = im.point([round(255 * (i / 255) ** g) for i in range(256)] * 3); im = ImageEnhance.Color(im).enhance(1.22); im = ImageEnhance.Contrast(im).enhance(1.1)
    im.filter(ImageFilter.UnsharpMask(2, 90, 2)).save("assets/cor/" + os.path.basename(p), quality=86)
os.makedirs("assets/cor", exist_ok=True)
with ProcessPoolExecutor(4) as e: list(e.map(f, glob.glob("assets/img/f-*.jpg")))
