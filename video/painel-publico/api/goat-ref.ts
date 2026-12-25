// Vídeo de referência guardado no armazenamento privado: GET /goat-ref/<uuid>.mp4 → link assinado.
// Só abre o que está citado no `link` de uma referência do cardápio (apagou a referência, o endereço para de funcionar).
import { sb } from "./_sb.js";
export async function GET(req: Request) {
  const nao = () => new Response("Não encontrado", { status: 404 });
  const id = new URL(req.url).searchParams.get("f")?.match(/^([0-9a-f-]{36})\.mp4$/)?.[1];
  if (!id) return nao();
  const { data: ref } = await sb.from("goat_referencias").select("id").like("link", `%/goat-ref/${id}.mp4`).limit(1);
  if (!ref?.length) return nao();
  const { data } = await sb.storage.from("goat-video").createSignedUrl(`uploads/${id}/instagram.mp4`, 3600);
  return data ? Response.redirect(data.signedUrl, 302) : nao();
}
