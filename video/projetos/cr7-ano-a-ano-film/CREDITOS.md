# Cristiano: gols ano a ano (9:16, 33 s, v6)

**Música (crédito obrigatório no post):** "Voltaic" Kevin MacLeod (incompetech.com). Licensed under Creative Commons: By Attribution 4.0. http://creativecommons.org/licenses/by/4.0/
**Fotos do Wikimedia Commons (crédito no post):** Ray Booysen (2006), Sam & Emer (2007), Gordon Flood (2008), Jan S0L0 (2009, 2010 duas fotos, 2011), Антон Зайцев (2018), Fanny Schertzer (2013), Biser Todorov (2014), Chris Deahr (2015), Дмитрий Садовников (2012), Кирилл Венедиктов (2017), Chensiyuan/Liondartois (2016), IamAlwaysHere (2019) (CC BY / CC BY-SA).
**Fotos do perfil oficial @Cristiano no X (2020 a 2026):** não são de banco livre; o uso depende do canal.
**Fotos publicadas no X por terceiros (2002 a 2005, sem banco livre nesses anos):** @ChampionsLeague, @ESPNFC, @XoW_cr7, @CRonaldoNews. Na v6, também as segundas fotos de 2003 a 2009 e 2011 a 2019 (@brfootball, @UEFAEURO, @FIFAWorldCup, @Squawka, @ChampionsLeague, @theMadridZone, @TeamCRonaldo, @CRonaldoNews, @ESPNFC); o endereço de cada uma é x.com/i/status/<número do arquivo> em `fotos_ano_b.json`. Os direitos são de agências; o dono foi avisado nas notas. Não ficam no git.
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

## v5 (pedido do dono: a troca de fotos incomodava, diminuir, e cada foto do respectivo ano)
Uma foto por ano, tela cheia, que só troca na virada (1,5 s): a nova sobe inteira e empurra a anterior. `fotos_ano.json` = foto e recorte de cada ano.
Datas: 2002 pré-época do Sporting (post da UEFA "2002"), 2003 estreia no United (16/08), 2004 Portugal (post "2004"), 2005 Liverpool x United (18/09), 2006 Chelsea (29/04), 2007 Chelsea (23/09), 2008 Celtic, 2009 Zaragoza (dez), 2010 set, 2011 Tottenham (abr), 2012 Portugal, 2013 Croácia (10/06), 2014 Ludogorets (01/10), 2015 Schalke (mar), 2016 Euro, 2017 Copa das Confederações, 2018 Copa, 2019 Torino (02/11), 2020 a 2026 data do post do @Cristiano.
Na v4 a mesma foto de abril de 2006 aparecia em 2003, 2004 e 2005, e a de 2015 em 2014.
`REAL` em `anima.js`: onde a foto tem bola, a amarela fica no lugar dela; nas outras sobe pelo vão. Som: um clique e um whoosh por ano.

## v6 (pedido do dono: a v5 ficou muito lenta; manter a troca de fotos, de forma mais natural)
1 s por ano (2 batidas; 2002 e 2013 com 1,5 s) e duas fotos do próprio ano: a 1ª (`fotos_ano.json`) sobe com o ano, a 2ª (`fotos_ano_b.json`, arquivo `<ano>b.jpg`) entra na batida em que os gols travam,
com o rosto na mesma altura, fusão de 0,17 s e a câmera avançando; a bola voa de uma foto para a outra e para no vão entre o número e GOLS. 30 qps com borrão de movimento nas viradas de ano.
Datas das segundas fotos: 2002 temporada 2002/03 do Sporting, 2003 estreia, 2004 Portugal x Holanda (30/06, na camisa), 2005 09/08, 2006 Copa, 2007 Roma (10/04), 2008 final em Moscou, 2009 apresentação no Real (julho), 2010 Osasuna (11/09),
2011 Copa do Rei (20/04), 2012 Manchester City (18/09), 2013 Suécia (19/11), 2014 Elche (setembro), 2015 Granada (05/04), 2016 final em Milão, 2017 final em Cardiff, 2018 Juventus (03/04), 2019 Atlético (12/03), 2020 a 2026 data do post do @Cristiano.

## Como refazer
`python3 baixa_fotos.py <pasta> && python3 fotos_ano.py <pasta> && python3 dados_js.py && python3 trata.py` -> `node render.js folha.jpg 2.3 13.8` (conferir) -> `DUR=33 node render.js bruto.mp4` -> `python3 som.py` -> `bash entrega.sh bruto.mp4 final.mp4`; `node capa.js capa.jpg`.
Gol novo: somar em `dados.json` (2026) e trocar "992", "991" e "FALTAM 8" em `anima.js`.

Fotos usadas nas versões 1 a 4 (a v5 usa só as citadas acima):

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
