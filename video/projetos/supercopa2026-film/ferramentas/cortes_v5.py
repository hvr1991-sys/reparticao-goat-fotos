"""v5: lista de planos em batidas (0,526 s) -> cortes.json"""
import json, os
L = [(0, None), (8, 'estadio'), (9, 'pen_foco'), (9.8, 'pen_corre'), (10.4, 'pen_bate'), (11.6, 'pen_salta'), (12.3, 'taca'), (14, 'toney_lado'), (14.8, 'verde'), (15.4, 'toney_fumo'), (16, None),
     (21, 'toney_rosto'), (22, 'toney_dom'), (22.9, 'toney_chute'), (23.8, 'toney_riso'), (24.6, 'verde'), (25.2, None),
     (28, 'cr_vem'), (29, 'cr_siu'), (30.6, 'falta_corre'), (31.4, 'falta_bola'), (32.2, 'falta_grito'), (33, None),
     (36, 'brace_corre'), (36.7, 'brace_pulo'), (37.4, 'cr_arranca'), (38.2, 'gol_canto'), (38.8, 'cr_salta2'), (39.5, 'cr_punho'), (40, None), (42, 'cr_baixa', 'mono'),
     (44, 'amarela'), (44.6, 'toney_gol2'), (45.3, 'cr_costas7'), (45.9, 'toney_lado'), (46.5, None)]
FIM = 43.1
json.dump([[round(round(x[0] * .526 * 30) / 30, 4), x[1], x[2] if len(x) > 2 else None, 0] for x in L] + [[FIM]], open(os.path.dirname(os.path.abspath(__file__)) + '/cortes.json', 'w'))
