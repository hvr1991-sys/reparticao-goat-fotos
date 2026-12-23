# FELIZ NATAL (16:9, 15 s)
Letreiro sólido atrás do apresentador, só contorno por cima dele. Sem mosca, trilha, efeitos ou legenda (pedido do briefing).
1. Bruto: `NATAL E ANO NOVO_thaue.mp4` (pedido do painel). Modelo: `rvm_resnet50_fp32.onnx` (github.com/PeterL1n/RobustVideoMatting, v1.0.0).
2. `python3 recorte.py bruto.mp4 rvm_resnet50_fp32.onnx` gera `pha/`.
3. `python3 montar.py bruto.mp4 pha saida.mkv [inicio-fim em quadros]`; conferir com `--quadros 1.2,3.4` (4º e 5º argumentos, saída = pasta).
4. Juntar o áudio original com `-c:a copy`; H.264 20 Mb/s em duas passadas.
Tempos, textos e posições: lista `CENAS` em `montar.py`. Fonte: Archivo (OFL).
Ajuste 1 (v2): imagem mais clara e com mais contraste. Curva `LUZ`, `FUNDO_LUZ` e `FUNDO_COR` em `montar.py` (precisa de `scipy`); textos, tempos e áudio iguais.
