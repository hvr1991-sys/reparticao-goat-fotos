"""Plano de cortes da v3 em batidas (0,526 s) -> cortes.json"""
import json, os
q = lambda n: round(round(n * .526 * 30) / 30, 4)
P = [(0,'pen_foco'),(2,'pen_bate'),(4,'pen_salta'),(5,'cr_baixa'),(6,'taca'),(8,'toney_dom'),(9,'toney_riso'),(11,'toney_rosto'),(12,'toney_chute'),(13,'toney_def'),(14,'toney_17'),
 (15,'cr_olho'),(17,'estadio'),(19,'cr_costas7'),(20,'falta_grito'),(21,'siu_longo'),(25,'falta_corre'),(26,'falta_bola'),(27,'pen_goleiro'),(29,'cr_riso'),(30,'toney_def'),(31,'brace_corre'),(32,'toney_gol2'),
 (33,'estadio'),(36,'verde'),(37,'amarela'),(38,'verde'),(39,'taca','ouro'),(42,'toney_fumo'),(43.5,'gol_canto'),(44,'cr_salta2'),(46,'cr_vem'),(47,'cr_arranca'),
 (48.5,'cr_punho'),(49.5,'brace_pulo'),(50,'toney_17'),(50.5,'falta_grito2'),(51,None)]
json.dump([[q(p[0]), p[1], p[2] if len(p) > 2 else None, 0] for p in P] + [[33.6]], open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cortes.json'), 'w'))
