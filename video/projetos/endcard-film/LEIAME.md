# Endcard GOAT (16:9, 13,6 s, sem legenda, sem trilha)
- `assets/presenter.mp4` (fora do git): `ffmpeg -i bruto.mp4 -vf "scale=1920:1080:flags=lanczos,fps=30000/1001" -c:v libx264 -crf 14 -pix_fmt yuv420p -c:a aac -b:a 256k assets/presenter.mp4` (bruto = `bruto[0]` do pedido no painel).
- `assets/cut/pessoa.webm`: `npx hyperframes remove-background` do vídeo inteiro (o pedido é o próprio gancho: letreiros passam atrás da apresentadora).
- Áudio final: `volume=7.2dB,alimiter=limit=0.89` → −14,0 LUFS.
