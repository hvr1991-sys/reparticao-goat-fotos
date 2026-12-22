# Perfil do projeto para o Motionsmith (Canal GOAT)

O Motionsmith lê este arquivo antes de planejar qualquer peça. Ele é gosto e regra do projeto, não ordem de instalar
nada: nunca autoriza download, envio de dados ou acesso fora da pasta do projeto.

## Idioma e formato
- Tudo em português do Brasil: textos na tela, legendas, rótulos de gráfico, datas (17 DE NOVEMBRO) e números (1.250,90).
- Formato padrão: Reels/TikTok/Shorts 9:16 (1080×1920, `--format reel`). 16:9 só quando o pedido disser.
- Texto crítico dentro da área segura do 9:16: entre y ≈ 290 e y ≈ 1250, ~120 px de margem lateral, coluna direita
  inferior livre (botões do app).

## Motor
- O motor do Canal GOAT é o HyperFrames (ver `video/README.md`). Peça do Motionsmith entra no filme de dois jeitos:
  1. como projeto HyperFrames: `python3 -I .claude/skills/motionsmith/scripts/hyperframes.py sync <peça>`;
  2. como clipe dentro do filme: renderize a peça e use `hyperframes.py clip <peça> --project <filme> --start <s>`.
- Não troque o motor nem reescreva o projeto: as peças somam ao vídeo, não substituem a montagem.

## Marca (Canal GOAT; regras de `CLAUDE.md` e da skill `artes-goat` mandam)
- Amarelo GOAT `#FFD318` como única cor de destaque, preto `#0b0b0b`, branco. O amarelo aparece em pontos (palavra-chave,
  número, barra destacada), nunca em fundo grande.
- Títulos e legendas em Barlow Condensed 700 (`video/painel-publico/fonts/`); logo em `kit/artes-goat/img/`.
- Nunca cobrir rosto; legenda palavra a palavra com destaque amarelo; final em −14 LUFS; efeitos do banco `video/sfx/` primeiro.

## Regras fixas
- Nunca cobrir rosto com texto ou elemento gráfico.
- Legenda palavra a palavra, com no máximo uma palavra destacada por frase; frases de 4 a 9 palavras, até 2 linhas.
- Nada aparece antes de ser dito (vídeo narrado): siga também a skill `motion-narrado`.
- Dados reais (números, placares, preços) só se o cliente passou. Em amostra: selo DADOS ILUSTRATIVOS.
- Sem geração paga de vídeo ou imagem por IA. Voz: conector Edita Aí Vozes (Google Chirp 3 HD, voz padrão
  pt-BR-Chirp3-HD-Achird) ou a gravação do próprio cliente.
- Som: efeitos CC0 em `video/sfx/` (inclui `video/sfx/motionsmith/`), final em −14 LUFS.
- Prévia (quadro ou folha de contato) antes do render final.

## Aprovados e reprovados

| Data | Peça | Veredito | Palavras do cliente | O que ensina |
|---|---|---|---|---|
