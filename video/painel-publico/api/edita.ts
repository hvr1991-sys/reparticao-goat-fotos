// EDITA AÍ, o editor pessoal: as mesmas ações do painel GOAT, com banco, arquivos e textos próprios (EDITA em _sb.ts).
import { atender } from "./goat-video.js";
import { EDITA, no } from "./_sb.js";
const f = (req: Request) => no(EDITA, () => atender(req));
export { f as GET, f as OPTIONS, f as POST };
