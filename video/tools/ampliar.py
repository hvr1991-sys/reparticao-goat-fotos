#!/usr/bin/env python3
"""Amplia imagens de baixa resolução (logo, foto, print) com Real-ESRGAN, o motor do Upscayl.
Uso: python3 video/tools/ampliar.py IMAGEM [--escala 4] [--modelo realesrgan-x4plus] [-o saida.png]
Procura, nesta ordem: o binário do Upscayl instalado (upscayl-bin), realesrgan-ncnn-vulkan no PATH.
Sem nenhum dos dois, amplia com Lanczos + nitidez do ffmpeg e avisa (resultado pior, mas não trava).
Para logo com fundo transparente, prefira o SVG/PNG original do cliente; ampliar não recria detalhes perdidos."""
import argparse, os, shutil, subprocess, sys, glob, platform
ap = argparse.ArgumentParser()
ap.add_argument("img"); ap.add_argument("--escala", type=int, default=4, choices=[2, 3, 4])
ap.add_argument("--modelo", default="realesrgan-x4plus"); ap.add_argument("-o", "--saida")
a = ap.parse_args()
out = a.saida or os.path.splitext(a.img)[0] + f"-x{a.escala}.png"
cands = [shutil.which("upscayl-bin"), shutil.which("realesrgan-ncnn-vulkan")]
if platform.system() == "Darwin":
    cands += glob.glob("/Applications/Upscayl.app/Contents/Resources/bin/upscayl-bin")
elif platform.system() == "Windows":
    cands += glob.glob(os.path.expandvars(r"%LOCALAPPDATA%\Programs\Upscayl\resources\bin\upscayl-bin.exe"))
else:
    cands += glob.glob("/opt/Upscayl/resources/bin/upscayl-bin")
exe = next((c for c in cands if c and os.path.exists(c)), None)
if exe:
    mdir = os.path.join(os.path.dirname(os.path.dirname(exe)), "models")
    cmd = [exe, "-i", a.img, "-o", out, "-s", str(a.escala), "-n", a.modelo]
    if os.path.isdir(mdir): cmd += ["-m", mdir]
    r = subprocess.run(cmd)
    if r.returncode == 0 and os.path.exists(out):
        print("ampliado com Real-ESRGAN:", out); sys.exit(0)
    print("Real-ESRGAN falhou (sem placa de vídeo compatível?); usando o ffmpeg.")
else:
    print("Upscayl não encontrado (instale em upscayl.org); usando o ffmpeg, com qualidade menor.")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.img, "-vf", f"scale=iw*{a.escala}:ih*{a.escala}:flags=lanczos,unsharp=5:5:0.8", out], check=True)
print("ampliado (lanczos):", out)
