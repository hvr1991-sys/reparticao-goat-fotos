# Match cut da comemoração do CR7 (16:9, 8 s, sem som)
Sem HyperFrames: `cut.py` monta tudo com OpenCV a partir do bruto (link no pedido do painel).
1. Quadros do bruto: `f/%04d.jpg` (prévia) e `g/%04d.png` (final), numerados a partir de 0 (`ffmpeg -vsync 0 -start_number 0`; PNG com `scale=in_color_matrix=bt709:in_range=tv,format=bgr24`).
2. `pose2.py 0..3` mede o corpo do atleta em cada quadro (já pronto em `q0..q3.json`; modelo `pose_landmarker_heavy` do MediaPipe em `pose_heavy.task`).
3. `edl.py` = ordem dos trechos `(quadro inicial, final, passo, escala mínima, margem)`, curvas de tamanho (SK) e posição (XK, YK).
4. `python3 cut.py` = folhas de conferência `t*.jpg` e saltos por corte; `python3 cut.py final.mp4` = vídeo.
Ideia: ombros sempre no mesmo ponto e corpo do mesmo tamanho em cada corte, com a pose avançando sempre para a frente
(corrida, impulso, braços no alto, giro, queda, pouso, de pé) e a câmera abrindo no fim até os pés.

Versões: `edl.py` = v2, curta (2,96 s, 20 cortes, 3 quadros por ângulo); `edl-v1.py` = v1 de 8 s (para refazer, copiar sobre `edl.py`).
A margem (`MG`, 5º valor do trecho) espelha a borda do quadro: conferir que não duplica braço nem jogador.
