#!/usr/bin/env python3
"""Pega a transcrição de um vídeo do YouTube usado como referência (legenda pública do próprio YouTube).
Uso: python3 video/tools/transcricao_youtube.py URL_OU_ID [--saida ref-transcricao.json] [--idiomas pt,en]
Grava JSON com [{texto, inicio, duracao}] e imprime o texto corrido. Use para estudar gancho, ritmo e roteiro
da referência; não copie o texto de terceiros no vídeo do cliente."""
import argparse, json, re
from youtube_transcript_api import YouTubeTranscriptApi
ap = argparse.ArgumentParser()
ap.add_argument("url"); ap.add_argument("--saida", default="ref-transcricao.json"); ap.add_argument("--idiomas", default="pt,pt-BR,en")
a = ap.parse_args()
m = re.search(r"(?:v=|youtu\.be/|shorts/|embed/)([\w-]{11})", a.url)
vid = m.group(1) if m else a.url
t = YouTubeTranscriptApi().fetch(vid, languages=a.idiomas.split(","))
lin = [{"texto": s.text, "inicio": round(s.start, 2), "duracao": round(s.duration, 2)} for s in t]
json.dump({"video": vid, "idioma": t.language_code, "trechos": lin}, open(a.saida, "w"), ensure_ascii=False, indent=1)
print(" ".join(x["texto"] for x in lin))
