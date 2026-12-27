---
name: linguagens-de-motion
description: Escolhe a linguagem de movimento e desenha o ritmo de um vídeo antes de animar (18 linguagens - tipografia cinética, dados, colagem editorial, transformação contínua, cursor, showreel etc.), com curva de energia, eventos por compasso, rajada de cortes e pausa planejada. Usar em vídeo criativo SEM referência, em abertura, vinheta, giro de notícias e lançamento, e sempre que disserem que ficou parado, sem graça, repetitivo ou com cara de IA. Com referência no pedido, ela manda; use daqui só o ritmo e o método de refazer.
---

# Linguagens de motion

Do huashu-motion (MIT, ver `LICENSE`). Os arquivos de apoio estão em inglês, no original. Isto **soma** às skills que já existem.

## Quem manda
1. O pedido e a referência dele. 2. `CLAUDE.md`, `video/MEMORIA.md` e as lições do pedido (no EDITA AÍ, sem marca do canal). 3. Esta skill.
Não cubra rosto com texto, não invente número ou frase, não imite personagem ou marca. Nada de assinatura de ferramenta no vídeo.

## Antes de escrever a primeira cena
1. **Escolha uma linguagem** na tabela e leia só o arquivo dela em `linguagens/`. No máximo três no mesmo vídeo, e só quando a troca significar algo.
2. **Escreva a folha de ritmo** (uma linha por trecho): `trecho | tempo | energia 0–10 | eventos por compasso | movimento | som`. Evento = corte, elemento que chega, câmera que começa ou para, palavra, pancada.
3. **Confira a folha:** algo forte em até 3 s; uma rajada de 5 a 8 cortes em 5 s perto do meio; o momento principal no ponto mais forte da música; no fim, a marca ou a informação parada por 1,5 s ou mais. Nenhum trecho maior que dois compassos sem novidade, fora a pausa planejada.
4. **Entre um trecho e outro mude pelo menos duas coisas:** tamanho do plano, velocidade, tipo de curva, câmera, quantidade na tela, cor de fundo, textura da música.
5. **Teste do slide:** se o quadro serviria de slide, dê a ele tela cheia, detalhe gigante, profundidade, tudo de uma vez ou colisão. Nunca a mesma saída duas vezes seguidas.

| Linguagem | Diz | Boa para |
|---|---|---|
| `kinetic-type` | afirmação com convicção | gancho, frase forte, lista, encerramento |
| `editorial-collage` | é real, olhe aqui | notícia, bastidor, história de clube |
| `data-story` | aqui está a prova | números, recordes, tabela, comparação |
| `photo-led` | mundo real | atleta, torcida, viagem, produto |
| `showreel` | variedade e domínio | melhores momentos, chamada, retrospectiva |
| `card-montage` | passo a passo pronto | giro de notícias, dicas, promoção |
| `continuous-morph` | tudo é uma coisa só | vinheta, recurso de app, laço |
| `cursor-demo` | funciona, é assim | demonstração de site ou app |
| `modular-grid` | preciso, técnico | ficha, escalação, especificação |
| `mechanism` | por que funciona | explicar regra, tática, conceito |
| `system-diagram` | como as partes se ligam | processo, chaveamento |
| `hand-drawn` | gente pensando alto | aula, anotação sobre a imagem |
| `flat-world` | escala, encanto | ciência, saúde, história longa |
| `character` | emoção | história em primeira pessoa (personagem original) |
| `3d-object` | dá para pegar | taça, produto, logo em 3D |
| `generative-field` | clima, inteligência | fundo de abertura, música |
| `liquid-glass` | premium | app, foto |
| `retro-digital` | cultura, atitude | games, nostalgia, tempero de outra linguagem |

Técnicas com receita (curvas, transições, câmera, texto): `tecnicas.md`. Tipos de vídeo com esqueleto e duração: `formatos.md`. Ritmo a fundo: `ritmo.md`.

## Quando disserem que ficou parado, sem graça ou com cara de IA
Polir não resolve. Leia `refazer.md`: meça antes (`ritmo.py`), diga o problema com números, refaça os planos e o ritmo, mantenha ideia, textos aprovados, cores e fontes. Mostre antes e depois com a mesma medida.

## Dicionário: o que está no original e o que usar aqui
| No original | Aqui |
|---|---|
| `om new`, `--template x`, `treatment.md` | projeto HyperFrames normal; planejamento no projeto. Os modelos não foram trazidos |
| `OM.spring`, `OM.springValue`, `OM.random`, `OM.camera`, `OM.space` | `video/motion/camera-mundo.js` (copiar para `assets/`) |
| `OM.vars` | variáveis do HyperFrames |
| `OM.beat(n)`, `OM.downbeat`, `OM.drop`, `OM.cue` | tempos medidos por `scripts/som/batida.py` e pela transcrição por palavra |
| `OM.sfx`, `OM.music`, `om sound`, `!stop(!` | trilha e efeitos em `<audio>`, pelas regras da skill `som-do-video` e do `video/sfx/` |
| `OM.clock`, `OM3.*` | linha do tempo do GSAP; 3D pelas skills `threejs-*` |
| `om render --blur` | render do HyperFrames |

## Conferir
`python3 video/tools/ritmo.py final.mp4 [--ref ref.mp4]`: acusa abertura parada, trecho morto, primeiro quadro vazio e ritmo longe da referência. O número diz que se mexe; se ficou bom, só vendo em velocidade normal, com som.
