"""Capa 1920x1080: sorriso do apresentador (4,35 s) com o FELIZ NATAL x3. Uso: python3 capa.py bruto.mp4 matte.npy natal-capa.jpg"""
import sys, cv2, numpy as np, compor as c
mt = np.load(sys.argv[2], mmap_mode="r"); i = round(4.35 * c.FPS)
c.camera = lambda t: 1
img = c.quadro(next(c.ler(sys.argv[1], i, 1)), mt[i], 6.7, c.rosto(mt[i].astype(np.float32) / 255))
cv2.imwrite(sys.argv[3], img, [cv2.IMWRITE_JPEG_QUALITY, 93])
