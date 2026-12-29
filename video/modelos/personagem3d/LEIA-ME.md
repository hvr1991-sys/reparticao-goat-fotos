# Personagem 3D por código (Three.js), sem gastar crédito

Para pedido "AI slop", mascote, caricatura, objeto com vida, humor absurdo ou cena 3D. Personagens originais, nada baixado.

- `boneco3d.js`: personagem de corpo inteiro (rosto, cabelo, uniforme, número) ou **qualquer objeto com rosto, braços e pernas** (bola, relógio, "1000").
- `render.mjs`: renderiza a cena no Chromium, quadro a quadro, com brilho nas luzes. Primeiro `folha` (segundos), depois o vídeo.
- `exemplo/cena.js` (perseguição, chute e comemoração num estádio) e `exemplo/elenco.js` (cortes de cabelo, todas as ações, texto 3D). Copie um deles para começar.

```bash
cd video && npm install   # uma vez
cp modelos/personagem3d/exemplo/cena.js projetos-edita/<slug>/cena.js
node modelos/personagem3d/render.mjs projetos-edita/<slug>/cena.js folha 0.5,1.5,3   # → folha.jpg na pasta da cena
node modelos/personagem3d/render.mjs projetos-edita/<slug>/cena.js cena.mp4 [de a]    # vídeo mudo
```

A cena exporta `W, H, FPS, DUR` e `prepara(canvas)`, que devolve `desenha(t)`; tudo depende só de `t` (sem relógio, sem `Math.random`).
Arquivos da pasta da cena são lidos por `/nome.ext`. Tempo: ~1,5 quadro/s em 1080×1920 com torcida e sombra (8 s de vídeo ≈ 2 a 3 min);
rode em segundo plano e, se passar de 20 s de vídeo, por trechos (`de a`).

## Personagem

```js
const h = cria(cena3d, { pele, cabelo, corte: "curto|cacheado|longo|careca", olho, camisa, detalhe, calcao, meia, chuteira, numero: 10, cabeca: 1.04 });
const o = cria(cena3d, { membro, chuteira, pele, olho, objeto: { malha, largura, altura, frente /* z da face */, sup /* (x,y)=>z se for curva */, rosto: 1 } });
const ciclo = h.passo(acoes.correr);                       // metros por ciclo, para o pé não escorregar
h.raiz.position.z = vel * t; h.pose(acoes.correr((vel * t / ciclo) % 1));
h.pose({ ...acoes.parado(t), ombroE: 120, boca: .6, olhaX: .5 });   // misturar e corrigir à mão
```

Ações: `parado(t)`, `andar(f)`, `correr(f)`, `apavorado(f)`, `chutar(k)` (contato em k≈.47), `bicicleta(k)` (contato em k≈.52), `comemorar(t)`. Gesto novo: `chaves(k, [[0, pose], [.4, pose], ...])`.
Rosto: `boca` 0–1, `sorriso` −1–1, `sobe` (surpresa), `brava`, `pisca`, `olhaX/olhaY`, `esbugalha`, `estica` (achata e estica no impacto). Fala: `boca` seguindo o volume da voz, quadro a quadro.
Prender objeto na mão ou no pé: `h.maoD.add(malha)`, `h.peD`.

## O que faz parecer animação de cinema, e não boneco de teste

- Um plano novo a cada 1–2 s, câmera sempre viva (acompanha, recua, treme no impacto); lente 30–40. Exagero: antecipação, impacto, reação no rosto.
- Rosto do personagem livre: conferir na folha se braço, bola ou outro personagem não tapa os olhos no plano dele.
- Luz quente de um lado, contraluz e céu em degradê; `NeutralToneMapping` (o ACES lava as cores). Cenário com fundo cheio (torcida, luzes, confete), nunca chão liso.
- Texto, legenda e som entram depois, na montagem; em toda ação, efeito de `video/sfx/`.
- Modelo pronto quando o assunto pedir: só licença livre (CC0), por exemplo KayKit no GitHub (`KayKit-Game-Assets/…`, com esqueleto e animações) via `GLTFLoader`; crédito nas notas se a licença exigir.
- Pessoa de verdade só como caricatura de desenho (cabelo, uniforme, número): nunca rosto realista, nem situação que a humilhe ou pareça registro real.
