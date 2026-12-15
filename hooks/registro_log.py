"""Registro de auditoria dos agentes: uma linha JSON por evento, em docs/memoria/registro-agentes.jsonl.

Guarda quem foi chamado, em qual plano, o veredito e quando o hook barrou (e por quê).
Não guarda o briefing nem a resposta dos agentes: eles podem conter segredo ou dado pessoal.
Desligue com a variável de ambiente TIME_DE_AGENTES_LOG=0. Nunca derruba o hook: erro de escrita é ignorado.
"""
import json
import os
import time
from pathlib import Path

ARQUIVO = Path("docs") / "memoria" / "registro-agentes.jsonl"


def raiz_do_projeto(cwd, plano=None):
    """Pasta que contém docs/memoria/, ou None se o projeto não usa a estrutura do time."""
    if plano is not None:
        return plano.parents[3]
    for base in [Path(cwd), *Path(cwd).parents]:
        if (base / "docs" / "memoria").is_dir():
            return base
    return None


def registrar(raiz, **evento):
    if os.environ.get("TIME_DE_AGENTES_LOG") == "0" or raiz is None:
        return
    try:
        if not (raiz / "docs" / "memoria").is_dir():
            return
        linha = {"quando": time.strftime("%Y-%m-%dT%H:%M:%S%z"), **{k: v for k, v in evento.items() if v}}
        with open(raiz / ARQUIVO, "a", encoding="utf-8") as f:
            f.write(json.dumps(linha, ensure_ascii=False) + "\n")
    except OSError:
        pass
