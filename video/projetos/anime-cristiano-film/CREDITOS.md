# Anime Cristiano (9:16, 50 s)
- Estilo decupado da referência do pedido (filme 2D em roxo, dourado e ciano): cenas emendadas pela câmera, linhas de velocidade, jornal que vira bola, fitas.
- Desenhos: Magnific (Nano Banana Pro) a partir dos quadros da referência; animação: Kling 2.5 (5 s por cena, 24 q/s). Conteúdo gerado por IA: marcar no post.
- Trilha: composta por IA no Magnific (ElevenLabs Music v2), 120 BPM; sem crédito obrigatório. Efeitos: banco do canal (`video/sfx/`).
- Dados: gol 992 em 23/12/2026, pênalti, Al-Nassr 3 x 1 Al-Ahli, final da Supercopa Saudita (Gulf News, Daily Sabah, SBS).

## Refazer
1. Clipes em `clipes/*.mp4` (fora do git; estão no Magnific do dono, 27/12/2026; quadros iniciais em `quadros/`).
2. `for c in clipes/*.mp4; do n=$(basename $c .mp4); mkdir -p f/$n; ffmpeg -i $c -vf scale=1080:1920 -q:v 2 f/$n/%03d.jpg; done`
3. `python3 gerar.py` (imagem.mkv; `gerar.py 1.6 3 9` só confere quadros; `--capa` faz a capa) e `python3 som.py` (som.wav); juntar com ffmpeg.
Criações no Magnific (creations_get): sofa fHdoflDCDY, tv 1lCFj8xr4r, madeira huDXauWvqL, mu LwFbL2JswO, rm lJqKlGlgv9, juv 6AS76XOiJO, nassr lJqKlnqgv9,
penalti bxhCkHc5Y2, jornal 3zwyZYtREY, praia ovcVo99829, fitas LwF5lOPswO, criancas bxhfbV75Y2, trilha vQpXmtba47 (`assets/trilha.mp3`).
