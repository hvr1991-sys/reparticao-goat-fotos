# Créditos: Feliz 2027

**Música (crédito obrigatório no post):** "EDM Detection Mode" Kevin MacLeod (incompetech.com). Licensed under Creative Commons: By Attribution 4.0. http://creativecommons.org/licenses/by/4.0/

**Fotos:** publicadas nos perfis oficiais no X (@Cristiano, @AlNassrFC, @AlNassrFC_EN, @SPL_EN, @FCBayern, @BlackYellow, @BrasileiraoB, @ECJuventude, @NWSL, @Concacaf, @GoldCup, @ChelseaFCW, @ArsenalWFC). Link de cada post e da original em `fotos.json`. Não são de banco livre: o uso depende do canal.
**Vídeos dos gols:** 990 e 991, @AlNassrFC_EN e @AlNassrFC; 992, vídeo de @Rtiban1 publicado por @FabrizioRomano. Links em `clipes.sh`. Não são de banco livre: o uso depende do canal.
**Efeitos:** `video/sfx/`. **Fontes:** Archivo, League Gothic, JetBrains Mono e Playfair Display (OFL).

**Narração:** Davi Monteiro (Magnific `audio_tts`, `eleven_v4`, voz 1455, estabilidade 0.35), em `assets/narracao-davi.mp3`. Marcar o post como conteúdo com voz gerada por IA.

## Como refazer (v9)
0. Fotos: baixar as originais (`fotos.json`) em `<w>/hi/`, `birefnet.onnx` em `<w>/`, `recorta7.py <w> . <ids>` (um processo por vez: dois juntos estouram a memória) e
   `python3 monta.py <w> assets/img 61 n14 n1 24 n2 n13 n7 n3 n11 35 n6 52 n9 10:239:580:1525:r7-10 61:240:825:1250:p7-61` (idem p7- com n14, n11, 52, n2, n3) `17:216:520:1283:p1000`.
1. Baixar os 4 vídeos citados em `clipes.sh` numa pasta e rodar `bash clipes.sh <pasta>` (gera `quadros/`, fora do git).
2. `python3 gerar.py` (fonttools e brotli) → `index.html`; animação em `anima.js`, tempos em segundos.
3. `python3 som.py <pasta>`, `node render.js bruto.mp4`, `G=-1.8 bash entrega.sh bruto.mp4 final.mp4` (com voz), `node capa.js capa.jpg`. Conferir: `node render.js folha.jpg 0 1.5 9.9`.

**v9 (ajuste 8):** voltou o gol 990: 990 = faltam 10, 991 = faltam 9, 992 = faltam 8 (1000 menos o gol), 7 a 1 em sequência. "FALTAM" escrito em cima do número nos gols e "faltam N gols" embaixo da barra. Narração nova do Davi, uma gravação só, dizendo "Faltam dez / nove / oito / sete!". Vídeo com 29,5 s; `O` = 12.

**v8 (ajuste 7):** a contagem são os gols que faltam para o 1000 contando com ele: 10 = gol 991, 9 = gol 992, 8 a 1 = os oito que faltam (saiu o gol 990 e o 8 entrou no timelapse; "faltam N gols" no lugar da porcentagem). O dono escreveu "faltam 80": é 8.
Narração nova do Davi, uma gravação só, com "Faltam oito!". Vídeo com 25,5 s; `O` = 8 em `anima.js` e `som.py`.

**v7 (ajuste 6):** narração do Davi, imagem idêntica à v6 (`mix.sh v6.mp4 v7.mp4` troca só o som, com `G=-1.8`). Uma gravação só, cortada em frases e posta no segundo de cada lance e letreiro (`FALAS` em `som.py`); trilha, torcida e efeitos abaixam só enquanto a voz fala. Sem voz: `som.py <pasta> --sem-voz`.

**v6 (ajuste 5):** cada gol com 5 s (antes 1 s): finalização inteira e comemoração, o 992 em câmera lenta de 50%. O 10/9/8 bate grande e encolhe embaixo da placa para não tapar a bola. Do 7 em diante tudo igual à v5, 12 s mais tarde (`O` em `anima.js` e `som.py`). Vídeo com 29,5 s.

**v5 (ajuste 4):** o final da v4 foi reprovado (Cristiano dissolvido na cintura, 7 pequeno, tela parada). Agora: corpo sempre até a base da tela, números gigantes e largos atrás dele na contagem, barra no alto;
aos 10 s cartaz "Feliz 20/2[7]" com as fotos ainda trocando; a câmera mergulha na camisa e sai no cartaz "2027, o ano do Milésimo", com a conta de 992 a 1000. Vídeo com 17,5 s.

**v4 (ajuste 3):** as ligas saíram; contagem de 10 segundos reais: 10 = gol 990, 9 = gol 991, 8 = gol 992, 7 a 1 = fotos do Cristiano trocando cada vez mais rápido com a barra de 2026 a 2027, e aos 10 s vira "Feliz 2027, o ano do Milésimo". Trilha levada a 120 BPM para cada segundo ter 2 batidas.
As cenas de ligas da v3 estão no branch `claude/stoic-shannon-rxfkcs`.

**v2 (ajuste 1):** o final com faixas de cor e fotos inteiras foi reprovado; entrou o Cristiano recortado sobre fundo marfim liso, 202 preto atrás dele, "Feliz" em serifa itálica e um fio amarelo, sem clarão, tremor nem confete.

**v3 (ajuste 2):** Curaçao virou CONCACAF (jogadores de Curaçao, México, Jamaica, EUA e República Dominicana); bloco novo da WSL (linhas vazadas que travam em amarelo, Chelsea e Arsenal);
timelapse do 7 com 15 fotos diferentes e 44 trocas em 6,6 s (antes 9 fotos em 2,8 s), acelerando até a foto final na batida 40. Saíram as fotos em que o 7 dobrado parecia 1 ou "?" (16, 28, 53). Vídeo com 22,5 s.
Busca de fotos: `https://api.fxtwitter.com/2/profile/<perfil>/media?count=100&cursor=…` (o X direto é bloqueado); baixar do pbs.twimg.com com até 3 por vez, senão dá 403 passageiro.
Recorte da jogadora da WSL: `recortar.py w5` (numa pasta com `hi/`, `cut/` e `birefnet.onnx`) → `assets/img/wsl.webp`.
