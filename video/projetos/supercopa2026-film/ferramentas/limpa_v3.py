"""Tira do recorte o homem de preto ao fundo no plano cr_salta2 (ficava na frente do letreiro AL NASSR). Uso: python3 limpa_v3.py <tmp>"""
import sys, json, os, numpy as np
C = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cortes.json')))
a = [round(x[0] * 30) for x in C[:-1] if x[1] == 'cr_salta2'][0]; f = f'{sys.argv[1]}/m_{a:04}.npy'; m = np.load(f)
for i in range(len(m)):
    x, y = (396, 690) if i < 9 else (450, 570) if i < 13 else (600, 540)
    m[i, :y, :x] = 0
np.save(f, m)
