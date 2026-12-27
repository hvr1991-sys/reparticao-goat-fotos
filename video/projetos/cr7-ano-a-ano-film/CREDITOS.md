# Cristiano: gols ano a ano (9:16, 45 s, v4)

**Música (crédito obrigatório no post):** "Voltaic" Kevin MacLeod (incompetech.com). Licensed under Creative Commons: By Attribution 4.0. http://creativecommons.org/licenses/by/4.0/
**Fotos do Wikimedia Commons (crédito no post):** Austin Osuide, Biser Todorov, Chensiyuan, Chris Deahr, Dynamomania.com, Fanny Schertzer, Fritz Duras, Gordon Flood, Guillaume Baviere, Hadi Abyar, IamAlwaysHere, Jan S0L0, LauraHale, Liondartois, Mahdi Zare, Meghdad Madadi, Oleg Dubyna, Photo beople/gowestphoto/ Tsutomu Takasu, Ray Booysen, Ruben Ortega, Sam & Emer, Sdo216, Soccer.ru, goatling, gowestphoto, wonker, Анна Нэсси, Антон Зайцев, Богдан Заяц, Дмитрий Садовников, Илья Хохлов/Ilya Khokhlov/Ilja Chochłow, Кирилл Венедиктов (CC BY / CC BY-SA). Tabela abaixo.
**Fotos do perfil oficial @Cristiano no X:** não são de banco livre; o uso depende do canal. Uma do Sporting já estava em `video/entrada/`.
**Efeitos:** `video/sfx/`. **Fonte:** League Gothic (OFL).

## Números
2002: 5, 2003: 1, 2004: 13, 2005: 15, 2006: 25, 2007: 34, 2008: 35, 2009: 30, 2010: 48, 2011: 60, 2012: 63, 2013: 69, 2014: 61, 2015: 57, 2016: 55, 2017: 53, 2018: 49, 2019: 39, 2020: 44, 2021: 47, 2022: 16, 2023: 54, 2024: 43, 2025: 41, 2026: 35. Soma = 992 (992 em 23/12/2026, Supercopa Saudita: Infobae, ESPN).
2003 a 2008 conferidos jogo a jogo (temporadas do Manchester United e gols pela seleção na Wikipédia); 2014 a 2025 em beIN Sports e World Soccer Talk; 2002 e 2010 a 2013 no FutDados (por busca); 2009 fecha pela soma; 2026 em ronaldorecords.com. A soma também bate com 957 no fim de 2025.
Opta não conta um gol de outubro de 2026 (dado como contra); aqui vale a conta da liga saudita, a do canal.

## Referência (GIF pin.it/5bN1HGkSc; arquivo em i.pinimg.com/originals, 190 quadros, 25 qps): v3
O dono reprovou a v1 e a v2 ("siga fielmente a referência"). Na v2 sobravam duas linhas de texto, total no alto, bloco alto demais, bolas cinza e foto parada.
A v3 usa as medidas do GIF: tabelas `POS` (topo e largura do bloco) e `BOLA_Y` (bola dentro do bloco), quadro a quadro, 38 quadros = 1 volta = 1,5 s = 1 ano.
Foto nova a cada quadro, empilhada em retângulos de tamanhos diferentes; número branco gigante; a mesma bola amarela girando por cima do número (desenho próprio em 3D, `bola3d.py`);
bloco branco que tapa e solta o número; o bloco que sai fica na frente do que entra; fundo preto sem cabeçalho.
Adaptação: o ano entra e vira "60 (bola) GOLS / EM 2011" no mesmo espaço, com a bola passando no vão.

## v4 (pedido do dono: "montagem de troca de fotos preencher a tela toda, sem a sobra preta em cima e embaixo")
Fotos em 1080×1920 o tempo todo: foto presa na bola em cima e, abaixo dela, outra foto cobrindo até a base (`cobre`, só a parte acima da bola real, para não haver duas bolas).
O ano novo sobe abrindo por cima do anterior, que segue cheio até ser coberto. Títulos sobre a foto com sombra; foto final puxada 230 px (`DX`) para o rosto não ficar sob a mosca.

## Como refazer
`python3 dados_js.py && python3 trata.py && python3 bola3d.py` -> `node render.js folha.jpg 3.1 14.2` (conferir) -> `DUR=45.5 node render.js bruto.mp4` -> `python3 som.py` -> `bash entrega.sh bruto.mp4 final.mp4`; `node capa.js capa.jpg`.
Gol novo: somar em `dados.json` (2026) e trocar "992", "991" e "FALTAM 8" em `anima.js`.
`prepara.py` só para trocar fotos. Sem foto livre de 2003 a 2005: usadas as do United de 2006.

| Arquivo no Commons | Autor | Licença |
|---|---|---|
| "Cristiano Ronaldo" (5013834435).jpg | Jan S0L0 | CC BY-SA 2.0 |
| "Cristiano Ronaldo" (5014441554).jpg | Jan S0L0 | CC BY-SA 2.0 |
| 2009-3-14 ManUtd vs LFC Ronaldo Tackling.JPG | Sdo216 | CC BY-SA 3.0 |
| 2019-20 Serie A - Torino v Juventus - Cristiano Ronaldo.jpg | IamAlwaysHere | CC BY-SA 4.0 |
| Al Jazira Club v Real Madrid CF, 13 December 2017 - 11.jpg | Hadi Abyar | CC BY 4.0 |
| Balon pegado a Cristiano.jpg | Jan S0L0 | CC BY-SA 2.0 |
| Bicicleta de Cristiano (4980938724).jpg | Jan S0L0 | CC BY-SA 2.0 |
| CR7 (JUV-LOK).jpg | Soccer.ru | CC BY-SA 3.0 |
| Chut de Cristiano (4264255114).jpg | Jan S0L0 | CC BY-SA 2.0 |
| Control de Cristiano Ronaldo (5593113173).jpg | Jan S0L0 | CC BY-SA 2.0 |
| Cristiano Ronaldo (163461623).jpeg | Oleg Dubyna | CC BY 3.0 |
| Cristiano Ronaldo (35480124482).jpg | Oleg Dubyna from Poltava, Ukraine | CC BY-SA 2.0 |
| Cristiano Ronaldo (4199159015).jpg | Jan S0L0 | CC BY-SA 2.0 |
| Cristiano Ronaldo (5353785323).jpg | Jan S0L0 | CC BY-SA 2.0 |
| Cristiano Ronaldo (5593113861).jpg | Jan S0L0 | CC BY-SA 2.0 |
| Cristiano Ronaldo (L), Luka Modric (R) - Croatia vs. Portugal, 10th June 2013.jpg | Fanny Schertzer | CC BY-SA 3.0 |
| Cristiano Ronaldo (links unten) im EM-Halbfinale gegen die Niederlande.jpg | Fritz Duras | CC BY-SA 3.0 |
| Cristiano Ronaldo - Celtic 2008.jpg | Gordon Flood | CC BY 2.0 |
| Cristiano Ronaldo 20120609 (1).jpg | Илья Хохлов/Ilya Khokhlov/Ilja Chochłow | CC BY-SA 3.0 |
| Cristiano Ronaldo 2017.jpg | Дмитрий Садовников | CC BY-SA 3.0 |
| Cristiano Ronaldo Euro 2016.jpg | Liondartois | CC BY-SA 4.0 |
| Cristiano Ronaldo Portugal 2018.jpg | Анна Нэсси | CC BY-SA 3.0 |
| Cristiano Ronaldo Portugal vs Brazil.jpg | wonker from London, United Kingdom | CC BY 2.0 |
| Cristiano Ronaldo and Andriy Shevchenko, 2007.jpg | Sam & Emer | CC BY 2.0 |
| Cristiano Ronaldo ante el Celta de Vigo.JPG | Ruben Ortega | CC BY-SA 4.0 |
| Cristiano Ronaldo free kick (5275969984).jpg | Jan S0L0 | CC BY-SA 2.0 |
| Cristiano Ronaldo of Manchester United, November 5, 2008, B.jpg | https://www.flickr.com/people/gowestphoto/ | CC BY 2.0 |
| Cristiano Ronaldo of Manchester United, November 5, 2008.jpg | Photo beople/gowestphoto/ Tsutomu Takasu] | CC BY 2.0 |
| Cristiano RonaldoEn el Real Madrid.JPG | Ruben Ortega | CC BY-SA 4.0 |
| Dribble de C.Ronaldo.jpg | Jan S0L0 | CC BY-SA 2.0 |
| Euro 2016 Cristiano Ronaldo.jpg | Chensiyuan | CC BY-SA 4.0 |
| FIFA World Cup 2006, Iran 0-2 Portugal (05).jpg | Mahdi Zare | CC BY 4.0 |
| FIFA World Cup 2006, Iran 0-2 Portugal (14).jpg | Mahdi Zare | CC BY 4.0 |
| Iran vs Portugal 2018 by Tasnimnews 24.jpg | Meghdad Madadi | CC BY 4.0 |
| New Zealand-Portugal (13).jpg | Кирилл Венедиктов | CC BY-SA 3.0 |
| Ozil and Ronaldo set up for a free kick.jpg | goatling | CC BY-SA 2.0 |
| Por-Mar (1).jpg | Антон Зайцев | CC BY-SA 3.0 |
| Por-Mar (4).jpg | Антон Зайцев | CC BY-SA 3.0 |
| Real Madrid - Zaragoza (4199159545).jpg | Jan S0L0 | CC BY-SA 2.0 |
| Real Madrid v Celta Vigo in Copa del Rey quarter-finals 0284.JPG | LauraHale | CC BY-SA 3.0 |
| Real Madrid v Copenhagen 2013-12-10 (11408605253).jpg | Guillaume Baviere from Copenhagen, Denmark | CC BY-SA 2.0 |
| Real Madrid vs. Atlético Madrid 28 September 2013 Set B 19.JPG | LauraHale | CC BY-SA 3.0 |
| RealM-Shahter15 (1).jpg | Богдан Заяц | CC BY-SA 3.0 |
| Ronaldo - Manchester United vs Chelsea.jpg | Ray Booysen | CC BY 2.0 |
| Ronaldo free kick.jpg | Gordon Flood from Trim, Ireland | CC BY 2.0 |
| Ronaldo scores.jpg | Austin Osuide | CC BY 2.0 |
| Ronaldo vs Ludogorets (51101071755).jpg | Biser Todorov (User:Biso) from Sofia, Bulgaria | CC BY-SA 2.0 |
| Ronaldo vs. FC Schalke 04 (16854146922).jpg | Chris Deahr | CC BY 2.0 |
| Rus-Por2012 (4).jpg | Дмитрий Садовников | CC BY-SA 3.0 |
| Vuelve Ronaldo (4136445456).jpg | Jan S0L0 | CC BY-SA 2.0 |
| ЕВРО-2012. Чехия - Португалия 0-1. 21 июня 2012 года — 251204.jpg | Dynamomania.com | CC BY-SA 4.0 |
| ЕВРО-2012. Чехия - Португалия 0-1. 21 июня 2012 года — 251228.jpg | Dynamomania.com | CC BY-SA 4.0 |

Posts de @Cristiano usados:
- https://x.com/Cristiano/status/1344341403564974081
- https://x.com/Cristiano/status/1346972806005858309
- https://x.com/Cristiano/status/1353365706340003842
- https://x.com/Cristiano/status/1366882482126278661
- https://x.com/Cristiano/status/1375064846467796993
- https://x.com/Cristiano/status/1377019810282881027
- https://x.com/Cristiano/status/1381279825256714240
- https://x.com/Cristiano/status/1424661515764895750
- https://x.com/Cristiano/status/1425785066043715586
- https://x.com/Cristiano/status/1446965936431448067
- https://x.com/Cristiano/status/1454522123700088834
- https://x.com/Cristiano/status/1465051800466300934
- https://x.com/Cristiano/status/1476681677162303491
- https://x.com/Cristiano/status/1553808180332969985
- https://x.com/Cristiano/status/1563569592844181508
- https://x.com/Cristiano/status/1572618993495838721
- https://x.com/Cristiano/status/1596934238628347905
- https://x.com/Cristiano/status/1598371099363971086
- https://x.com/Cristiano/status/1601314186554138624
- https://x.com/Cristiano/status/1620481444752789505
- https://x.com/Cristiano/status/1621601837051691012
- https://x.com/Cristiano/status/1631766944964571137
- https://x.com/Cristiano/status/1633201900496535552
- https://x.com/Cristiano/status/1639041562553335809
- https://x.com/Cristiano/status/1640108079726428162
- https://x.com/Cristiano/status/1759966383700398340
- https://x.com/Cristiano/status/1761380429259534400
- https://x.com/Cristiano/status/1778876702455742955
- https://x.com/Cristiano/status/1779918345006952898
- https://x.com/Cristiano/status/1785406342364025140
- https://x.com/Cristiano/status/1854981589513781393
- https://x.com/Cristiano/status/1857553062023356817
- https://x.com/Cristiano/status/1859282118599393608
- https://x.com/Cristiano/status/1897397796124398039
- https://x.com/Cristiano/status/1907547560811622414
- https://x.com/Cristiano/status/1917327623421563126
- https://x.com/Cristiano/status/1940016960982396969
- https://x.com/Cristiano/status/1956694107394338868
- https://x.com/Cristiano/status/1976391936593608947
- https://x.com/Cristiano/status/1997283140373815633
- https://x.com/Cristiano/status/2012232035490726293
- https://x.com/Cristiano/status/2017333494859301023
- https://x.com/Cristiano/status/2037608661736923229
- https://x.com/Cristiano/status/2041609412112990691
- https://x.com/Cristiano/status/2066633206690959454
- https://x.com/Cristiano/status/2071053640194757009
- https://x.com/Cristiano/status/2094540466620387652
- https://x.com/Cristiano/status/2112254614955504016
- https://x.com/Cristiano/status/2124863224885723471
