"""Refaz os vídeos do apresentador deste projeto a partir do bruto (não vão para o git).

Uso: python3 montar_apresentador.py bruto.mp4 rvm_resnet50_fp32.onnx
  - assets/presenter.mp4: bruto sem as pausas (mesmos cortes da voz.wav, achados por correlação do áudio)
  - assets/cut/rN.webm: recorte com RobustVideoMatting (ONNX, CPU) + máscara de pessoa do MediaPipe nos ombros (tira a cadeira)
    (precisa de: pip install onnxruntime opencv-python-headless mediapipe; apt libegl1 libgles2; MC_MODEL=selfie_multiclass_256x256.tflite)
Modelo: https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_resnet50_fp32.onnx
"""
import subprocess, sys, os
OFF = [0.801, 1.123, 3.631375, 3.774625, 3.968625, 4.103625, 4.225625, 6.067625, 6.177625, 7.567625, 7.883375, 9.937375, 12.38425, 12.523249999999999]   # deslocamento bruto - voz de cada trecho (s)
CUTS = [8.115, 11.07, 17.135, 24.635, 35.06, 37.345, 39.49, 47.375, 48.55, 60.995, 65.765, 74.24, 79.975]  # emendas no tempo do vídeo editado (s)
RECORTE = [(0, 2.05), (17.135, 21.25), (39.49, 43.65), (57.5, 61.05), (69.45, 74.3)]   # ajuste 6: VOZÃO começa na emenda 17,135; ajuste 5: palavra gigante atrás da cabeça (referência), recorte só nesses 5 ganchos
bruto, modelo = sys.argv[1], sys.argv[2]
c = [0] + CUTS + [83.55]
f = [f"[0:v]trim={c[k] + OFF[k]:.4f}:{c[k + 1] + OFF[k]:.4f},setpts=PTS-STARTPTS[v{k}]" for k in range(len(OFF))]
f.append("".join(f"[v{k}]" for k in range(len(OFF))) + f"concat=n={len(OFF)}:v=1:a=0,fps=30[o]")
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", bruto, "-filter_complex", ";".join(f), "-map", "[o]",
                "-c:v", "libx264", "-crf", "14", "-preset", "fast", "-pix_fmt", "yuv420p", "assets/presenter.mp4"], check=True)
os.makedirs("assets/cut", exist_ok=True)
if len(sys.argv) > 3 and sys.argv[3] == "--so-video": sys.exit(0)
for i, (a, b) in enumerate(RECORTE):
    subprocess.run([sys.executable, __file__.replace("montar_apresentador.py", "rvm_recorte.py"), "assets/presenter.mp4", str(a), str(b), f"assets/cut/r{i}.webm", modelo], check=True)
