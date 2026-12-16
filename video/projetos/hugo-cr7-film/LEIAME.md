# Hugo Moura x Cristiano Ronaldo (Henrique Veiga) — edição completa 9:16, sem legenda, sem trilha

Refazer do zero:
1. Bruto: Drive `1kjpKfqXf3-KgdRZ9NsA8wPEvJEEj2ECC` (4K em pé, 126 s) → `ffmpeg -i bruto.mp4 -vf scale=1080:1920,fps=30 assets/bruto1080.mp4`.
   Apoio (pasta Drive `1RlyeQzDzp2EhrX_fV9qO7-PsGMSYLjua`): fotos em `assets/img/`, lances em `assets/video/fayha.mp4`
   (3k8o…mp4 1,5–8,9 s) e `assets/video/hugo-gol.mp4` (ssstwitter…mp4 6,2–11,6 s).
2. `python3 montar.py` → `assets/video/base.mp4` (sem pausas/respiros, só a 2ª tomada das duas frases regravadas).
3. `python3 ../../tools/recorte_ganchos.py assets/video/base.mp4 0-4.45 50.85-52.16 66.4-68.4 81.2-82.85`
   e depois `python3 limpar_recorte.py assets/video/base.mp4 <mesmas janelas>` (o modelo junta as camisas penduradas
   atrás do apresentador; o script deixa só cabeça/tronco) → renomear `gancho-NN-limpo.webm` para `gancho-NN.webm`.
4. `python3 gerar.py` → `index.html`; `hyperframes render`; −14 LUFS em duas passadas; entrega ≤45 MB. Capa: `capa.html`.

Ajuste 1 (v2): desfoque de fundo do gancho de abertura mais leve (6 px, `#blur0`) entrando e saindo devagar (0,5 s / 0,45 s);
os outros ganchos com desfoque 12 px e fade de 0,25 s. Animações variadas: palavras do gancho com 4 entradas (slam, slide,
drop, stretch); telas cheias entram por cortina em 4 direções (friso amarelo horizontal ou vertical) ou íris com aro amarelo;
textos com mask, swing, foco, drop, além de slam/up/pop. Entrega `hugo-cr7-sem-legenda-v2.mp4`.

Ajuste 2 (v3): referência de edição trocada pelo Reel que o dono anexou (motion "kinetic": palavras pequenas digitadas uma a uma
junto da palavra-chave grande, estilhaços de pixels, traço à mão em volta da palavra, câmera que se afasta e cartões flutuando).
No GOAT: kickers brancos (`KICK`) digitados com foco em cada gancho; estilhaços amarelos (`#bG`/`#bT`) em cada palavra grande;
anel à mão em CR7 e 990; telas cheias entram e saem por mosaico de pixels amarelo/preto (`mosaico()`, origem variando);
"esse confronto" e "homens de confiança" viraram cenas com o apresentador encolhido num cartão de borda amarela (`afasta()`)
e as polaroids flutuando em volta; títulos e chips entram palavra a palavra com foco. Sons novos: Transição Digital,
Futurista Click, HUD Sound e Zoom Lente (banco do dono). Entrega `hugo-cr7-sem-legenda-v3.mp4`, capa `hugo-cr7-capa-v3.jpg`.
