# Artes da marca que o painel usa (você cria as suas)

O editor da edição rápida (`editor.js`) carrega estes arquivos desta pasta. Todos PNG com fundo transparente.

| Arquivo | Tamanho | O que é |
|---|---|---|
| `simples.png` | 744×231 | tarja simples: faixa onde vão a linha 1 (texto principal) e a linha 2 (crédito); fica em x 167, y 1227 |
| `aspas.png` | 744×296 | tarja de citação (com aspas); x 167, y 1199 |
| `dividida.png` | 1080×294 | faixa da tela dividida com aspas (vídeo em cima, foto embaixo, a faixa cobre a emenda em y 878) |
| `dividida-sem.png` | 1080×230 | faixa da tela dividida sem aspas (y 906) |
| `mosca-marca.png` | 300×183 (aparece com 150 px) | logo do canto superior direito |
| `mosca-marca-parceiro.png` | 300×302 | logo da marca + parceiro |
| `logo-amarelo.png` | qualquer, proporcional | versão clara do logo (opção "Marca (versão clara)") |
| `mosca16-marca.png`, `mosca16-amarelo.png` | ~161×99 | moscas para entregas 16:9 (posição em `POS16`) |

As posições padrão de cada modelo estão no topo de `editor.js` (`MOD`, `MOD16`, `POS16`): ajuste se as suas artes tiverem outro tamanho.

A vinheta de fim (opção 16:9) é `video/vinheta/vinheta-16x9.webm`: 4 s, VP9 com transparência, 1920×1080, começando com uma varredura de 0,4 s que passa por cima do fim do vídeo.

Na sessão do Claude as mesmas artes ficam em `marca/` na raiz (ver `COMO-PRODUZIR.md`, "Mosca").
