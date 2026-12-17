# 20 primeiros gols do CR7 (vertical 9:16)

Bruto: link do Drive do ajuste 1 do pedido (compilado 16:9, 12min35s, 15 jogos da Saudi Pro League).
- `cortes.json`: para cada gol, o lance ao vivo (com a narração) e até 1 replay; `jogo` = letreiro no início do jogo.
- `rastrear.py bruto.mp4 cortes.json track.json yolov8m.pt`: posição da bola (YOLO, 4 qps) em cada trecho.
- `montar.py bruto.mp4 track.json trab/`: recorte 9:16 seguindo a bola (suavizado), tira o logo original (delogo)
  e, nos trechos com a tarja original, aproxima (altura 840) para ela ficar fora do quadro.
- `letreiro.py`: letreiro GOAT animado (barra amarela + aba "SAUDI PRO LEAGUE").
Sem trilha e sem efeitos sonoros (pedido). Áudio original em −14 LUFS.

## Ajuste 2 (bruto novo já vertical, 1080x1920, 249 s, montado pelo dono com a tarja GOAT de baixo)
- Sem rastrear a bola: o vídeo do dono fica como está, só com os letreiros por cima.
- `gols-v2.json`: início do lance ao vivo de cada gol (sem contar replay) e o nome do jogo no 1º gol de cada jogo.
- `letreiro2.py <pasta> <n> ["JOGO"]`: bloco preto "GOL n" + barra amarela com o jogo (sem a aba SAUDI PRO LEAGUE),
  brilho passando pelas letras uma vez na entrada; gols seguintes do mesmo jogo mostram só o bloco do número.
- Sobreposição em y=130 (barra em 330–486), 0,15 s depois do corte; áudio original +3 dB com limitador (−14 LUFS).

## Ajuste 3 ("tirar a tarja de baixo e cobrir com a nova")
- `letreiro3.py <bruto.mp4> <pasta>`: mede quando a tarja de baixo do bruto aparece (molde do escudo) e põe o letreiro
  GOAT (bloco "GOL n" + barra amarela com o jogo, brilho na entrada) no lugar dela, de x=0 a 1060, y 1559–1751,
  de 1,0 s antes até 0,75 s depois da tarja original (o escudo cresce antes e encolhe depois). Gols sem jogo: só o
  bloco "GOL n", 3,6 s, no mesmo lugar. Nada mais no topo. `plano-v3.json` = tempos usados.
- Sobreposição única em y=1545 (concat de PNGs), áudio +2,9 dB com limitador (−14,1 LUFS).

## Ajuste 4 ("ignore o replay: contagem só na primeira vez que o gol passa")
- Revisão quadro a quadro: o GOL 3 estava no replay aberto (40,2 s); o lance ao vivo começa em 22,69 s → `gols-v2.json` corrigido.
- GOL 9 (lance ao vivo 120,5–123,4) passava ~1 s no replay de perto: terceiro campo em `gols-v2.json` = fim máximo do letreiro.
- `plano-v4.json` = tempos usados. Mesma sobreposição/áudio do ajuste 3 (−13,9 LUFS).
