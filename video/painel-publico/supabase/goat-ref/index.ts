// Vídeo de referência guardado no bucket privado: GET /goat-ref/<uuid>.mp4 → link assinado de 1 h.
// Só abre o que está citado no `link` de uma referência do cardápio (apagou a referência, o endereço para de funcionar).
import { createClient } from "npm:@supabase/supabase-js@2";
const sb = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!);

Deno.serve(async (req) => {
  const id = new URL(req.url).pathname.match(/\/([0-9a-f-]{36})\.mp4$/)?.[1];
  if (!id) return new Response("Não encontrado", { status: 404 });
  const { data: ref } = await sb.from("goat_referencias").select("id").like("link", `%/goat-ref/${id}.mp4`).limit(1);
  if (!ref?.length) return new Response("Não encontrado", { status: 404 });
  const { data } = await sb.storage.from("goat-video").createSignedUrl(`uploads/${id}/instagram.mp4`, 3600);
  return data ? Response.redirect(data.signedUrl, 302) : new Response("Não encontrado", { status: 404 });
});
