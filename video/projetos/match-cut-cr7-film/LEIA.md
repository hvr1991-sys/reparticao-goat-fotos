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

## v3: lettering vazado "4 ANOS / DE CR7 / NA SPL"
Mesma montagem da v2 (`edl.py`), com `letra.py` por cima:
1. Exportar os quadros já enquadrados em `base/%03d.png` (função `fr` do `cut.py`) e `pos.npz` (`X, Y, T=s*size[F], cut, F, S=s, SH=sh[F]`).
2. `seg.py birefnet-general-lite.onnx ml` recorta só o atleta (~9 s por quadro; um processo por vez, por causa da memória). Nos quadros 0–3 usar `R=960` (braço aberto).
   Depois `limpa.py` (usa `retoque.py`, polígonos à mão para tirar torcida e devolver braços) grava as máscaras finais em `mf/`.
3. `letra.py base mf folha.jpg` = conferência; `letra.py base mf final.mp4` = vídeo.
Ideia: letras só de contorno, paradas enquanto o vídeo corta. Linhas 1 e 3 passam atrás dele, a do meio passa na frente do corpo e
atrás da cabeça: parece que ele atravessa as letras. `ajustes.py` corrige à mão a posição da cabeça onde a pose errou.

## v4: lettering cheio no padrão GOAT, todo atrás do atleta
Mesma montagem da v2. "4 ANOS" gigante em amarelo e "DE CR7 NA SPL" em branco, Barlow Condensed Bold.
1. PNG do bruto em `g/` e `python3 exporta.py` (grava `base/` e `pos.npz`).
2. `seg.py bl.onnx ml` (BiRefNet-general-lite do rembg, ~12 s por quadro) e `limpa.py` (máscaras em `mf/`).
3. `python3 letra_goat.py base mf folha.jpg` = conferência; `python3 letra_goat.py base mf final.mp4` = vídeo.

## v5: lettering minimalista (referência do dono: "6 GOLS DO CR7 / CONTRA O AL HILAL")
Mesma montagem da v2 e fundo quase natural (só sombra leve do lado do texto). Bloco pequeno e inclinado à esquerda, atrás do atleta:
o número conta 1-2-3-4, "ANOS DE CR7" sai de trás do 4 e a tarja amarela abre com "NA SPL" em preto. Tudo no lugar em ~1,4 s.
1. `g/`, `exporta.py`, `seg.py` (UM processo por vez: dois juntos estouram a memória) e `limpa.py`, como na v4.
2. `python3 letra_min.py base mf folha.jpg` = conferência; `python3 letra_min.py base mf final.mp4` = vídeo.
Capa: quadro 30 com `E,X0,Y0=.50,44,440` e `lettering(60)`, para o CR7 aparecer inteiro.
