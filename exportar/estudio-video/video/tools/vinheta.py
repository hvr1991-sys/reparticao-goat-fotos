"""Vinheta Estúdio no fim de vídeo 16:9 (opção "Vinheta Estúdio no final" do painel, campo `vinheta` do pedido).
Uso: python3 vinheta.py entrada.mp4 saida.mp4
A vinheta (video/vinheta/vinheta-16x9.webm, 4 s, com transparência) começa com uma varredura de 0,4 s que passa POR CIMA
do fim do vídeo e depois fica no escudo sobre preto: o último quadro do vídeo fica parado por baixo enquanto ela entra.
O som do vídeo some em fade nesses 0,4 s e o som da vinheta entra junto. Saída ≤45 MB, H.264 + AAC, mesmo quadro de entrada."""
import json, os, subprocess, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
VINHETA = os.path.join(os.path.dirname(AQUI), "vinheta", "vinheta-16x9.webm")
ENTRA = 0.4  # duração da varredura transparente da vinheta (12 quadros a 30 fps)


def sonda(caminho):
    info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", caminho],
                                     capture_output=True, text=True, check=True).stdout)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    return float(info["format"]["duration"]), v["width"], v["height"], v.get("avg_frame_rate", "30/1"), any(s["codec_type"] == "audio" for s in info["streams"])


def filtros(dur, w, h, fps, tem_audio, dv):
    """filter_complex: entrada 0 = vídeo, 1 = vinheta (decodificada com alfa)."""
    t0 = max(0.0, dur - ENTRA)
    fc = (f"[0:v]tpad=stop_mode=clone:stop_duration={dv - ENTRA:.3f},setsar=1[b];"
          f"[1:v]scale={w}:{h},format=yuva420p,setpts=PTS-STARTPTS+{t0:.3f}/TB[vn];"
          f"[b][vn]overlay=eof_action=pass,fps={fps},format=yuv420p[v];"
          f"[1:a]aformat=sample_rates=48000:channel_layouts=stereo,adelay={int(t0 * 1000)}:all=1[an]")
    if tem_audio:
        fc += (f";[0:a]aformat=sample_rates=48000:channel_layouts=stereo,afade=t=out:st={t0:.3f}:d={ENTRA},apad[a0];"
               "[a0][an]amix=inputs=2:normalize=0:duration=longest[a]")
    else:
        fc += ";[an]anull[a]"
    return fc, t0 + dv


def aplicar(entrada, saida):
    dur, w, h, fps, tem_audio = sonda(entrada)
    if w <= h:
        sys.exit("A vinheta Estúdio é só para vídeo 16:9 (deitado).")
    dv = sonda(VINHETA)[0]
    fc, total = filtros(dur, w, h, fps, tem_audio, dv)
    kbps = min(int(45 * 8 * 1024 * 1024 / total / 1000 - 192), 8000)
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", entrada, "-c:v", "libvpx-vp9", "-i", VINHETA, "-filter_complex", fc,
                        "-map", "[v]", "-map", "[a]", "-t", f"{total:.3f}", "-c:v", "libx264", "-preset", "slow", "-b:v", f"{kbps}k",
                        "-maxrate", "9M", "-bufsize", "12M", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709",
                        "-colorspace", "bt709", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", saida],
                       capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"vinheta falhou:\n{r.stderr[-2000:]}")
    mb = os.path.getsize(saida) / 2**20
    assert mb <= 48, f"{saida} ficou com {mb:.1f} MB"
    print(f"{saida} ({mb:.1f} MB, {total:.1f} s com a vinheta)")


if __name__ == "__main__":
    _fc, _t = filtros(10.0, 1920, 1080, "30/1", True, 4.0)
    assert abs(_t - 13.6) < 1e-6 and "adelay=9600" in _fc and "afade=t=out:st=9.600" in _fc
    if len(sys.argv) == 3:
        aplicar(os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]))
