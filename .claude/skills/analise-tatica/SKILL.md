---
name: analise-tatica
description: Monta análise tática de um lance de futebol em vídeo no padrão do Canal GOAT. Toca, volta, congela e desenha círculo no jogador, seta, espaço livre, rastro da bola e cronômetro, deitado ou em pé. Use para "analisa esse lance", "como nasceu o gol", "desenha no lance", "mostra o impedimento", "prancheta", "congela e circula" ou qualquer explicação de jogada com vídeo.
---

# Análise tática de lance

Ferramenta: `video/tools/lance.py` (Python, OpenCV e ffmpeg; `setup-ferramentas.sh` instala o que falta). Ela gera um MP4 que entra no editor como qualquer clipe. Não muda nada do que o editor já faz.

## Regras
- **O vídeo vem do canal**, com direito de uso confirmado. Não baixe lance da internet nem esconda logo ou crédito do dono da imagem.
- **Nada inventado.** Só escreva o que se vê ou o que o Hugo informou. Velocidade da bola, distância e posição de impedimento não saem desta ferramenta: ela desenha linhas à mão, não mede o campo. Nunca apresente a linha como prova de impedimento.
- **Primeiro o lance inteiro, depois a explicação.** Cada parada diz uma coisa só, com um texto curto. De duas a quatro paradas por lance, de 1,8 a 2,4 s.
- **Cor tem dono:** amarelo é o jogador ou time que se acompanha, branco é o adversário (`"lado":"rival"`).
- Texto nunca cobre jogador. Sem `em`, a ferramenta escolhe um lugar livre e avisa se não achar.
- Mostre a prévia e espere o ok antes de montar.

## Lições do primeiro lance real (Al-Ittihad 3 a 3)
- **Confira o que aconteceu antes de escrever.** Placar da tela, comemoração e número da camisa podem enganar: quem é abraçado pode ter dado o passe. Confirme autor e assistência em mais de uma fonte.
- **Corte de câmera no meio do lance:** ache o segundo exato e ponha dois pontos em `camera`, um logo antes e outro logo depois, senão a imagem desliza.
- **Lance longo:** não precisa tocar inteiro e voltar. Pare no momento do passe, siga, pare de novo. Fica mais curto e prende desde o primeiro segundo.
- **Palavra com dois sentidos:** "inversão de jogo", não "virada de jogo", que parece virada no placar.
- Numa parada com dois círculos, ponha primeiro quem o texto nomeia: o texto procura lugar perto do primeiro.

## Passo a passo
1. Assista ao lance e anote os segundos: passe, corrida, chute, gol.
2. Em cada parada: `python3 video/tools/lance.py quadro lance.mp4 3.2 q.png`. Leia as coordenadas na régua. Jogador se marca pelos **pés**.
3. Para o círculo acompanhar alguém: `python3 video/tools/lance.py seguir lance.mp4 3.2 4.6 960 530 45`. **Abra a folha de conferência.** Se ele trocar de jogador num cruzamento, ou avisar que está incerto, leia a posição certa num quadro em que o jogador esteja inteiro e repita com ela no fim: `... 45 3.9,1120,540`.
4. Escreva o roteiro e rode `python3 video/tools/lance.py previa roteiro.json`. Confira cada círculo e seta na imagem.
5. Depois do ok: `python3 video/tools/lance.py montar roteiro.json`.

## Roteiro
```json
{"video":"lance.mp4","saida":"analise.mp4","formato":"9:16","titulo":"Como nasceu\n*o gol*","logo":"goat.png",
 "camera":[[0,700,520],[2.6,1080,540]],
 "trechos":[
  {"tipo":"toca","de":0,"ate":5.5},
  {"tipo":"volta","de":5.5,"ate":1.7},
  {"tipo":"congela","em":1.7,"dur":2.4,"desenhos":[
    {"tipo":"circulo","em":[1015,477],"lado":"rival"},
    {"tipo":"area","pontos":[[1090,430],[1300,430],[1385,700],[1110,700]],"entra":0.5},
    {"tipo":"texto","texto":"Espaço livre","apoio":"nas costas da zaga","entra":0.8}]},
  {"tipo":"toca","de":1.7,"ate":2.6,"vel":0.5,"desenhos":[{"tipo":"circulo","pontos":[[1.7,968,530],[2.6,1125,532]]}]}]}
```
Coordenadas sempre em pixels do vídeo original, tempos em segundos do original.

| Campo | O que faz |
|---|---|
| `formato` | `16:9` ou `9:16` |
| `enquadra` | em pé: `faixa` (título em cima, lance no meio) ou `corte` (lance na tela toda) |
| `titulo` | só na faixa: até 2 linhas curtas; `*palavra*` sai em amarelo |
| `camera` | `[tempo, x, y]` do ponto que fica no centro. Em pé, use sempre |
| `altura_faixa` | em pé, na faixa: 1060 é o normal; 900 mostra mais largura do campo |
| `zoom` | 1 é o normal; até uns 1,5 sem perder nitidez |
| `logo` | PNG sem fundo: logo **ou** bodinho, nunca os dois |
| `narracao`, `narracao_em` | arquivo de voz e o segundo em que entra; o som do jogo abaixa sozinho |

| Trecho | Campos |
|---|---|
| `toca` | `de`, `ate`, `vel` (0.5 a 0.8 para câmera lenta) |
| `volta` | `de` maior que `ate`, `dur` |
| `congela` | `em`, `dur`, `proteger` (lista `[x,y,raio]` que o texto não pode cobrir) |

`"cronometro": 1.75` em `toca` ou `congela` conta o tempo do lance a partir desse segundo, e `"para"` trava o número. Só vale se o vídeo original estiver em velocidade normal.

| Desenho | Campos |
|---|---|
| `circulo` | `em` ou `pontos` (do `seguir`), `raio` |
| `seta`, `linha` | `de`, `ate`, `curva` (-0.4 a 0.4), `tracejada` para corrida ou intenção |
| `area` | `pontos` do espaço |
| `rastro` | `pontos` `[tempo,x,y]` da bola, lidos à mão a cada 3 ou 4 quadros |
| `foco` | `em`, `raio`: escurece o resto |
| `texto` | `texto` (2 ou 3 palavras), `apoio`, `em` se quiser fixar |

Todos aceitam `entra` (segundos depois do começo do trecho), `lado` e `cor`.

## Exemplo
`exemplo/` tem um lance desenhado por computador e os dois roteiros prontos. Teste com `python3 video/tools/lance.py previa .claude/skills/analise-tatica/exemplo/exemplo.json`.

## Limites
- Até 90 s de vídeo original por roteiro; saída a 30 quadros por segundo.
- O desenho passa atrás da perna do jogador quando o gramado é verde. Em areia ou quadra, ele fica por cima.
- O rastreador segue jogador, não a bola.
- Câmera muito aberta deixa o jogador pequeno: prefira a imagem de maior resolução.
