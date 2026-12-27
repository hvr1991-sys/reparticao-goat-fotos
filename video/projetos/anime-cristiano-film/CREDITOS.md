# Anime Cristiano (9:16) — v2, 64,5 s
- Estilo decupado da referência do pedido (filme 2D em roxo, dourado e ciano): cenas emendadas pela câmera, linhas de velocidade, jornal que vira bola, fitas.
- Desenhos: Magnific (Nano Banana Pro); animação: Kling 2.5 (5 s por cena, 24 q/s). Conteúdo gerado por IA: marcar no post.
- Trilha: composta por IA no Magnific (ElevenLabs Music v2), 120 BPM, remontada nos compassos; gritos de SIIIU: ElevenLabs Sound Effects (`assets/siu/`). Sem crédito obrigatório. Efeitos: banco do canal (`video/sfx/`).
- Mapa-múndi: Natural Earth (domínio público), desenhado por `mapa.py`.
- Dados: gol 992 em 23/12/2026, pênalti, Al-Nassr 3 x 1 Al-Ahli, final da Supercopa Saudita (Gulf News, Daily Sabah, SBS).

## O que mudou na v2 (ajuste 1)
- Abertura própria (rua à noite, janela, família na sala, menina com a bola) no lugar da cena do sofá copiada da referência; ele sai da TV para a menina.
- Câmera em movimento em todas as cenas; mapa-múndi em perspectiva com SIIIU em Brasil, Portugal, Nigéria, Arábia Saudita e Japão e depois todos juntos.
- Final novo: "Todo herói já foi criança", salto e pouso no estádio, contagem de 1 a 992, faltam 8, Rumo ao gol 1000 com as crianças.

## Refazer
1. Clipes em `clipes/*.mp4` (fora do git; estão no Magnific do dono, 27/12/2026; quadros iniciais em `quadros/`).
2. `for c in clipes/*.mp4; do n=$(basename $c .mp4); mkdir -p f/$n; ffmpeg -i $c -vf scale=1080:1920 -q:v 2 f/$n/%03d.jpg; done`
3. `python3 gerar.py` (imagem.mkv; `gerar.py 1.6 3 9` só confere quadros; `--capa` faz a capa) e `python3 som.py` (som.wav); juntar com ffmpeg. `mapa.py` desenha o mapa em `f/mapa.png` na primeira vez.
Criações no Magnific (creations_get): voo VXZzHoQMMU, tv2 BhWVrfKoQR, madeira huDXauWvqL, mu2 8a0DKWiIrU, rm2 rgEHNCnxtc, juv 6AS76XOiJO, nassr2 3zwyew7REY,
penalti bxhCkHc5Y2, jornal 3zwyZYtREY, praia ovcVo99829, fitas LwF5lOPswO, criancas bxhfbV75Y2, ceu jUQbRn9LD0, siu BhWVkIHoQR, trilha vQpXmtba47 (`assets/trilha.mp3`).
