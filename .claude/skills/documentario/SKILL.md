---
name: documentario
description: Monta vídeo de história ou documentário a partir de um tema (trajetória de atleta, clube, marca, produto ou evento), com pesquisa conferida, atos, cartelas, dados com fonte, trilha que cresce e revisão. Use para "conta a história de", "documentário", "retrospectiva", "linha do tempo", "a trajetória de".
---

# Documentário por código
Do Cinematic Video Skill (MIT, mylxsw), adaptado para português, vertical e HyperFrames.

## Regras do estúdio que mandam aqui
- Isto soma ao que já existe. Marca, cores, fontes e formatos do cliente vencem qualquer regra desta skill.
- Nada de serviço pago de imagem, vídeo ou voz por IA. Voz só pelo caminho já usado no projeto.
- Nunca cobrir rosto com texto. Dado, placar ou frase só se o cliente passou.
- Não imitar personagem, artista, marca ou obra conhecida: o estilo é ponto de partida, a peça é original.
- Mostre folha de contato antes do vídeo final. Som final em −14 LUFS.

## Etapas (pare para aprovação nas marcadas com ✋)
1. **Pedido:** assunto, até que data, tom, duração, formato e o que o cliente já tem de imagem.
2. **Pesquisa:** liste os marcos e confira cada um em fonte oficial e numa segunda fonte. Faça uma tabela: data, fato, fonte. Fato sem fonte não entra. Dado contestado aparece com autoria ("segundo o clube").
3. ✋ **Roteiro em atos:** abertura com pergunta ou cena forte → título → 3 a 5 atos → fecho. Ato é uma ideia, não uma faixa de datas.
4. ✋ **Quadros-chave:** um por ato, no estilo escolhido (skill `estilos-cinema`).
5. **Montagem:** planos com `receitas-de-plano`, mapa com `anim-map-route`, gráfico com `video/motion/d3`. Foto e vídeo só do cliente ou com licença livre anotada; nunca baixar foto de pessoa da internet.
6. **Som:** cresce um degrau por ato; cartela de ato respira antes da pancada (skill `som-do-video`).
7. **Revisão:** skill `revisao-de-motion`. Entregue junto a tabela de fatos e o que ficou de fora de propósito (polêmica, processo, lesão), para o cliente decidir.

## Tempo
| Formato | Duração | Atos | Cada cena |
|---|---|---|---|
| Reel, TikTok, Short | 45 a 90 s | 3 | 3 a 6 s |
| YouTube | 3 a 8 min | 4 a 6 | 8 a 14 s |

Tudo o que se lê já está na tela na metade da cena; depois disso, tempo parado para ler.

## Guias completos
`referencias/`: `research.md`, `story-and-pacing.md`, `visual-system.md`, `music.md` e `qa.md`. Eles foram escritos para vídeo horizontal em Remotion e em chinês: use o método, não os comandos nem os tamanhos.
