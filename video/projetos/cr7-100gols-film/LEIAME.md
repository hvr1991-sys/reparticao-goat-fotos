# cr7-100gols-film

Lettering transparente para abrir o vídeo dos 100 gols do CR7. `index.html` (HyperFrames, 1920×1080, fundo transparente).

- Renderizar quadros com alfa: `npx hyperframes render --format png-sequence --fps 30 --output seq`
- MOV com alfa (PNG, cabe no limite de 45 MB): `ffmpeg -framerate 30 -i seq/frame_%06d.png -c:v png -pix_fmt rgba cr7-100gols-lettering-alfa.mov`
- Prévia sobre fotos: fundo montado com ffmpeg (zoompan nas fotos de `../cr7-shabab-film/assets/img`) + `overlay`.
- Para trocar número/nome: `#num` (contador vai até 100 no script), `#kick` (nome), `#tagtx`.
