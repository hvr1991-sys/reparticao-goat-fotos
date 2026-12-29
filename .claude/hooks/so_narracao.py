#!/usr/bin/env python3
"""Editor GOAT e EDITA AÍ: do Magnific, só narração gasta crédito (pedido do dono, 29/12/2026).
Hook PreToolUse das ferramentas mcp__Magnific*: recusa o resto quando a sessão foi aberta por um pedido de um dos painéis.
Conversas com o dono não mudam. Teste: python3 .claude/hooks/so_narracao.py --teste"""
import json, re, sys

LIVRES = re.compile(r"(audio_tts(_direction)?|audio_timing_get|magnific_start|simulate_cost|account_\w+|guides_\w+|creation_status"
                    r"|creations_(get|wait|read|list|search|show|cost|register_download)|audio_voices_(list|show)|\w+_models_list)$")
LIBERADOS = ("e79a0b0a",)  # pedido que já estava em produção com imagens geradas; o dono deixou terminar


def motivo(ferramenta, conversa):
    """Texto da recusa, ou None se pode."""
    # o prompt da rotina também cita a tag, então o payload é o que vem entre a ÚLTIMA abertura e o fechamento
    antes, fim, _ = conversa.partition("</routine-fire-payload>")
    payload = antes.rsplit("<routine-fire-payload>", 1)[-1] if fim else ""
    if not re.search(r"/api/(edita|goat-video)", payload) or any(f"pedido={p}" in payload for p in LIBERADOS):
        return None
    if LIVRES.match(ferramenta.rsplit("__", 1)[-1]):
        return None
    return ("Nos pedidos dos painéis (GOAT e EDITA AÍ) só a narração pode gastar créditos do Magnific. Não gere imagem, vídeo, música nem efeito por lá: "
            "faça por código, com o material do pedido ou com banco de licença livre (COMO-PRODUZIR.md, seção Crédito do Magnific).")


def teste():
    p = "leia o <routine-fire-payload> (api /api/edita)\n<routine-fire-payload>\npedido=%s\napi=https://x/api/%s\n</routine-fire-payload>"
    novo, velho, goat = p % ("aaaa1111-1", "edita"), p % ("e79a0b0a-9", "edita"), p % ("bbbb2222-1", "goat-video")
    M = "mcp__Magnific_MCP__"
    for f in ("images_generate", "video_generate", "audio_music_generate", "audio_sfx_generate", "video_speak", "images_upscale", "spaces_run", "plugin_call"):
        assert motivo(M + f, novo) and motivo(M + f, goat), f
        assert not motivo(M + f, velho) and not motivo(M + f, "conversa normal"), f
    for f in ("audio_tts", "audio_tts_direction", "audio_voices_list", "creations_wait", "creations_register_download", "account_balance"):
        assert not motivo(M + f, novo) and not motivo(M + f, goat), f
    print("ok")


if "--teste" in sys.argv:
    teste()
else:
    d = json.load(sys.stdin)
    with open(d["transcript_path"], encoding="utf-8", errors="replace") as f:
        m = motivo(d["tool_name"], f.read(400_000))  # o payload é a primeira mensagem
    if m:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": m}}))
