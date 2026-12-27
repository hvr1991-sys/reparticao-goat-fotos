# Gol desenhado (bicicleta de Cristiano Ronaldo, Juventus 0 x 3 Real Madrid, 03/04/2018)
- Referência do dono: "Gol desenhado" (contorno à mão a 12 desenhos/s, papel azul, GOL/OPS escritos, minicenas que viram estrelas).
- Desenho 100% por código, traçado a partir do lance real (vídeo da UEFA usado só como estudo). Nenhuma imagem do jogo aparece no filme nem está nesta pasta.
- Sons: banco do dono (`video/sfx/`); chutes e bola na rede sintetizados no `som.py`. Sem música de terceiros, sem crédito obrigatório.

## Refazer
`mkdir -p trabalho/estudo && xz -dkc gente.pkl.xz > trabalho/estudo/gente.pkl && ./monta.sh trabalho/estudo trabalho saida.mp4`
(precisa de opencv-python e numpy; `PY=` escolhe o python). `python3 filme.py trabalho/estudo saida/ 70 82` desenha só alguns quadros.
Textos, tempos e posições: `filme.py` (roteiro em `R`, letreiros em `jogo`). Capa: `capa.py`.
