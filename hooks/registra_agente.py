"""Hook PostToolUse (ferramenta Agent): registra no log de auditoria que um agente do time terminou.

Só registra chamadas do time (briefing que cita docs/memoria/ ou começa com "Você é o <papel> desta tarefa").
Não guarda o briefing nem a resposta, só o veredito (APROVADO, REPROVADO...) quando a resposta traz um.
"""
import json
import re
import sys

import registro_log
from confere_instrucoes import contexto_do_time

VEREDITO = re.compile(r"\b(APROVADO|REPROVADO|INCONCLUSIVO|STATUS:\s*bloqueado)\b")


def texto_da_resposta(resposta):
    if isinstance(resposta, str):
        return resposta
    if isinstance(resposta, dict):
        if isinstance(resposta.get("text"), str):
            return resposta["text"]
        return texto_da_resposta(resposta.get("content", resposta.get("result", "")))
    if isinstance(resposta, list):
        return "\n".join(texto_da_resposta(i) for i in resposta)
    return ""


def main():
    try:
        entrada = json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))
        ctx = contexto_do_time(entrada)
        if not ctx:
            return
        achado = VEREDITO.search(texto_da_resposta(entrada.get("tool_response")))
        ferramenta = entrada.get("tool_input") or {}
        registro_log.registrar(
            ctx["raiz"], evento="executado", agente=ferramenta.get("subagent_type") or "general-purpose",
            papel=ctx["papel"], plano=ctx["plano"], descricao=ferramenta.get("description"),
            veredito=achado.group(1) if achado else None, sessao=(entrada.get("session_id") or "")[:8],
        )
    except Exception:  # o log nunca atrapalha o trabalho
        return


if __name__ == "__main__":
    main()
