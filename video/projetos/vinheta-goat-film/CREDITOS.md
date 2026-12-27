# Vinheta GOAT (9:16, 7,8 s)
Refeita sobre a vinheta de referência do pedido (motion de Ary Aragão, Pinterest), quadro a quadro: mesmos cortes, piscadas e trocas de fundo.
- Imagem: escudo e logo do canal (`kit/artes-goat/img/`), vetorizados por `prepara.py`. Linhas do fundo geradas pelo mesmo script.
- Som: batida própria sintetizada em `som.py` + efeitos do banco `video/sfx/`. Nenhuma música de terceiros, sem crédito no post.
- Refazer: `node render.js quadros/` → `python3 som.py som.wav` (numpy) → `bash monta.sh quadros som.wav vinheta-goat.mp4`.
- Em `anima.js`, `f` = número do quadro na referência (quadro do vídeo + 10).
