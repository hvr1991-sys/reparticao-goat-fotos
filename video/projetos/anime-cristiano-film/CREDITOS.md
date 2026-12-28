# Anime Cristiano (9:16) — v6, 64,5 s (para postar DEPOIS do gol 993)
- Estilo decupado da referência do pedido (filme 2D em roxo, dourado e ciano): cenas emendadas pela câmera, linhas de velocidade, jornal que vira bola, fitas.
- Desenhos: Magnific (Nano Banana Pro); animação: Kling 2.5 (5 s por cena, 24 q/s). Conteúdo gerado por IA: marcar no post.
- Trilha: composta por IA no Magnific (ElevenLabs Music v2), 120 BPM, remontada nos compassos; gritos de SIIIU: ElevenLabs Sound Effects (`assets/siu/`). Sem crédito obrigatório. Efeitos: banco do canal (`video/sfx/`).
- Mapa-múndi: Natural Earth (domínio público), desenhado por `mapa.py`.
- Dados: conferido em 28/12/2026, ele estava com 992 (não jogou Al-Nassr 1 x 2 Al-Wasl, 27/12); o 993 ainda não tinha saído. Gol 992 em 23/12/2026, pênalti, Al-Nassr 3 x 1 Al-Ahli, final da Supercopa Saudita (Gulf News, Daily Sabah, SBS).

## O que mudou na v2 (ajuste 1)
- Abertura própria (rua à noite, janela, família na sala, menina com a bola) no lugar da cena do sofá copiada da referência; ele sai da TV para a menina.
- Câmera em movimento em todas as cenas; mapa-múndi em perspectiva com SIIIU em Brasil, Portugal, Nigéria, Arábia Saudita e Japão e depois todos juntos.
- Final novo: "Todo herói já foi criança", salto e pouso no estádio, contagem de 1 a 992, faltam 8, Rumo ao gol 1000 com as crianças.

## O que mudou na v3 (ajuste 2)
- Só o chute antes do jornal (20,05 a 26 s): respira, corre com passadas reais, close do pé na bola, meio segundo de voo visto de trás do gol, rede estufa, comemoração de frente. O resto é igual à v2.
- Clipes novos: corrida40 xSuqpsNjfW (Kling 4.0), batida Sy5r8JJUb8, rede jUQbdimLD0, festa u5omzUPQLD (Kling 3.0); quadros `penalti_v3`, `batida`, `rede_ini`, `rede_fim`, `festa`. O clipe `penalti` não é mais usado.

## O que mudou na v4 (ajuste 3)
- "Sonhando com o 7": as crianças ficam de pé, com os dois pés no chão (clipe `criancas_v4`).
- Final refeito de 51 s em diante, sem SIIIU repetido, sem recorte repetido e sem crianças pulando: a menina da abertura sai de casa com a bola, todos entram
  no campo de mãos dadas (992, faltam 8), ele entrega a bola, e as bolas viram os zeros do 1000 no céu da rua do começo.
- Clipes novos (Kling 3.0): criancas_v4 gOb1HEnSXO, porta rgEHfhJxtc, tunel p8GW2Rvehw, entrega 1lCFavNr4r, telhado yijgxz5PW9. `siu` e `criancas` não são mais usados.

## O que mudou na v5 (ajuste 4)
- Ele não sai mais da TV: joga dentro da tela, a menina assiste encantada e a câmera mergulha na TV direto para o Sporting (a cena da Ilha da Madeira saiu).
- Caminhada com um ângulo novo a cada corte: frente rente ao chão, perseguição por trás, arco lateral, guindaste, chuteira, órbita, por trás com arco, rosto ao corpo inteiro.
- Clipes novos (Kling 3.0): tv5 gObrc1xSXO, encanto P3LUdUm42C, scpf eIz01T1dqL, scpc cpiAFzB0eP, mual EbBmyvCuuO, juvf 8a0psX2IrU, mucos 3zwPmySREY; quadros
  `tv_v5`, `encanto`, `scp_frente`, `scp_costas`, `mu_alto`, `juv_frente`, `mu_costas`. O clipe `madeira` não é mais usado; `tv2` só até 5 s.

## O que mudou na v6 (ajuste 5)
- Vídeo pronto para o gol 993: GOL 993, jornal "993 GOLS!!!", "O gol 993 virou brincadeira", contagem até 993, FALTAM 7, capa 993.
- O pênalti e "Supercopa 23.12.2026" (eram do 992) saíram; entrou jogada aberta entre dois marcadores e "E VEIO MAIS UM", sem adversário, data nem competição.
- Quando o gol sair: `FICHA` no topo do `gerar.py` recebe competição e data; `GOL` muda todos os números, menos o do jornal (clipe `jornal993`).
- Clipes novos: jogada vQe5mxTa47 (Kling 4.0), jornal993 LwHPx9XswO (Kling 2.5); quadros `jogada`, `jornal_993`. `corrida40` e `jornal` não são mais usados.

## Refazer
1. Clipes em `clipes/*.mp4` (fora do git; estão no Magnific do dono, 27/12/2026; quadros iniciais em `quadros/`).
2. `for c in clipes/*.mp4; do n=$(basename $c .mp4); mkdir -p f/$n; ffmpeg -i $c -vf scale=1080:1920 -q:v 2 f/$n/%03d.jpg; done`
3. `python3 gerar.py` (imagem.mkv; `gerar.py 1.6 3 9` só confere quadros; `--capa` faz a capa) e `python3 som.py` (som.wav); juntar com ffmpeg. `mapa.py` desenha o mapa em `f/mapa.png` na primeira vez.
Criações no Magnific (creations_get): voo VXZzHoQMMU, tv2 BhWVrfKoQR, madeira huDXauWvqL, mu2 8a0DKWiIrU, rm2 rgEHNCnxtc, juv 6AS76XOiJO, nassr2 3zwyew7REY,
penalti bxhCkHc5Y2, jornal 3zwyZYtREY, praia ovcVo99829, fitas LwF5lOPswO, criancas bxhfbV75Y2, ceu jUQbRn9LD0, siu BhWVkIHoQR, trilha vQpXmtba47 (`assets/trilha.mp3`).
