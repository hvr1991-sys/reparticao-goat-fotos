"""Escreve roteiro.json e dados.json (batidas). Rodar só quando mudar texto ou batida: python3 prepara.py"""
import json
T = ["Estamos chegando com o Giro GOAT especial de Natal!",
"E bora ver o que marcou o futebol neste mês de dezembro.",
"Dia dois, acabou o Brasileirão. Flamengo fechou como campeão, com oitenta e dois pontos. E o Botafogo e o Inter caíram para a Série B.",
"Dia seis, o Palmeiras é penta campeão da Copa do Brasil, dois a um em cima do Grêmio, na final que aconteceu em Brasília.",
"No Intercontinental, o Verdão parou nos pênaltis, contra o Sundowns da África do Sul, e quem levantou a taça foi o PSG.",
"Na Alemanha, o Leverkusen passa o Natal na liderança, com trinta e um pontos, e o artilheiro é o Schick, com catorze gols.",
"Indo para a Arábia Saudita, o Al Hilal goleou e segue na ponta da tabela, com quarenta e três pontos.",
"Teve também um presente para a torcida santista: Neymar renova com o Santos até o fim de dois mil e vinte e sete.",
"E ontem, aqui na tela do Canal GOAT, deu Al Nassr, três a um em cima do Al Ahli, e o título da Supercopa Saudita, com um gol do Cristiano Ronaldo, novecentos e noventa e dois na carreira.",
"E a gente aqui no GOAT te deseja um Feliz Natal, e até o próximo Giro!"]
json.dump([{"id": f"n{i}", "txt": t} for i, t in enumerate(T)], open("roteiro.json", "w"), ensure_ascii=False, indent=1)
def b(de, tema, heroi, *keys, z=1.0, **k): return {"de": de, "tema": tema, "z": z, "heroi": heroi, "keys": [list(x) for x in keys], **k}
C = [
 (["Giro de dezembro", "marcou"], [
  b("E", "l", "cr7", ("FUTEBOL", "futebol"), rot="pilula"),
  b("neste", "y", "palm", ("DEZEMBRO", "dezembro"), rot="pilula", risco=1)]),
 (["Brasileirão", "Brasileirão"], [
  b("Dia", "d", "brasileirao", ("BRASILEIRÃO", "Brasileirão"), rot="pilula", cartao=["calendario", "dois", "e", ["2", "DEZ"]]),
  b("Flamengo", "l", "fla", ("FLAMENGO", "Flamengo"), ("CAMPEÃO", "campeão"), risco=0),
  b("com", "y", "fla", ("82 PONTOS", "oitenta"), z=1.08, risco=1, cartao=["tabela", "dois", "d", [["1", "Flamengo", 82], ["2", "Palmeiras", 75]]]),
  b("Botafogo", "d", "bota", ("BOTAFOGO", "Botafogo"), tag=["CAIU", "Botafogo", "e"]),
  b("Inter", "l", "inter", ("INTER", "Inter"), tag=["SÉRIE B", "Série", "d"])]),
 (["Copa do Brasil", "Palmeiras"], [
  b("Dia", "l", "palm", ("PALMEIRAS", "Palmeiras"), ("PENTA", "penta"), rot="pilula", alto=1, cartao=["calendario", "seis", "e", ["6", "DEZ"]]),
  b("Dois", "d", "gomez", ("2×1", "Dois"), cartao=["placar", "Dois", "d", [["Palmeiras", 2], ["Grêmio", 1]]], tag=["FINAL EM|BRASÍLIA", "final", "e", "alto"])]),
 (["Intercontinental", "Intercontinental"], [
  b("No", "l", "goleiro", ("VERDÃO", "Verdão"), ("PÊNALTIS", "pênaltis"), rot="barra", cima=1, cartao=["placar", "Sundowns", "d", [["Sundowns", 5], ["Palmeiras", 4]]]),
  b("E", "y", "trofeu", ("PSG", "PSG"), rot="pilula", risco=1, cartao=["placar", "PSG", "d", [["PSG", 2], ["Sundowns", 0]]])]),
 (["Bundesliga", "Alemanha"], [
  b("Na", "l", "schick2", ("LEVERKUSEN", "Leverkusen"), ("LÍDER", "liderança"), rot="pilula"),
  b("com", "d", "schick2", ("31 PONTOS", "trinta"), z=1.08, risco=1, cartao=["tabela", "um", "d", [["1", "Leverkusen", 31], ["2", "Freiburg", 30]]]),
  b("artilheiro", "y", "schick", ("ARTILHEIRO", "artilheiro"), ("SCHICK", "Schick")),
  b("catorze", "l", "schick", ("14 GOLS", "catorze"), z=1.08, risco=1, cartao=["bola", "gols", "d"])]),
 (["Saudi Pro League", "Arábia"], [
  b("Indo", "d", "marti", ("AL HILAL", "Al"), ("4×0", "goleou"), rot="barra", cartao=["placar", "goleou", "d", [["Al Hilal", 4], ["Al Riyadh", 0]]]),
  b("ponta", "y", "marti", ("LÍDER", "ponta"), ("43 PONTOS", "quarenta"), z=1.08, cartao=["tabela", "três", "d", [["1", "Al Hilal", 43], ["2", "Al Nassr", 40]]])]),
 (["Neymar no Santos", "Neymar"], [
  b("Teve", "l", "presente", ("PRESENTE", "presente"), rot="pilula", risco=1, tag=["PRO|SANTISTA", "torcida", "e"]),
  b("Neymar", "d", "neymar", ("NEYMAR", "Neymar"), ("RENOVA", "renova")),
  b("até", "l", "neymar", ("2027", "dois"), z=1.06, rot="pilula", risco=1, cartao=["calendario", "fim", "d", ["31", "DEZ"]])]),
 (["Supercopa Saudita", "Nassr"], [
  b("E", "d", "taca2", ("LOGO", "Canal"), rot="barra"),
  b("deu", "l", "taca", ("AL NASSR", "Al"), risco=1),
  b("Três", "d", "taca2", ("3×1", "Três"), z=1.06, cartao=["placar", "Três", "d", [["Al Nassr", 3], ["Al Ahli", 1]]]),
  b("título", "l", "taca", ("CAMPEÃO", "título"), ("SUPERCOPA", "Supercopa")),
  b("Com", "d", "cr7", ("CR7", "Cristiano"), rot="barra"),
  b("novecentos", "l", "cr7", ("992", "novecentos"), z=1.06, risco=1, tag=["GOLS NA|CARREIRA", "carreira", "e"])]),
 (["Canal GOAT", "próximo"], [
  b("E", "d", "presente", ("LOGO", "GOAT"), ("FELIZ NATAL", "Feliz"), rot="barra"),
  b("até", "d", "presente", ("LOGO", "próximo"), z=1.04)])]
# cx, top = centro da cabeça e topo no recorte; s = escala; x, y = onde o topo da cabeça fica na tela
H = json.load(open("herois.json"))
json.dump({"herois": H, "vinheta": [["brasileirao", "d"], ["fla", "l"], ["neymar", "d"], ["marti", "y"], ["schick", "l"], ["cr7", "d"]],
           "cenas": [{"voz": f"n{i + 1}", "heroi": bs[0]["heroi"], "barra": br, "batidas": bs} for i, (br, bs) in enumerate(C)]}, open("dados.json", "w"), ensure_ascii=False, indent=1)
