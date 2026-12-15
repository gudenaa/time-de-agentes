#!/usr/bin/env python3
"""Roda os comandos da definição de pronto do projeto e devolve a evidência pronta para a passagem.

Uso: python verifica.py <projeto> [--tela] [--api] [--limite 600] [--saida arquivo.md]

- Lê docs/projeto/definicao-de-pronto.md e executa cada comando entre crases das linhas das seções
  "Sempre" (sempre), "Quando há tela" (--tela) e "Quando há API ou banco" (--api).
- Só roda o que o próprio projeto declarou ali. Não inventa comando e não instala nada.
- Imprime a tabela "Verificações executadas" que o revisor e o QA colam na passagem.
- Código de saída: 0 tudo passou · 1 algum comando falhou ou passou do tempo · 2 não há comando para rodar.
  O mesmo script serve de gatekeeper no CI (veja templates/verifica-ci.yml).
"""
import argparse
import re
import subprocess
import sys
import time
import unicodedata
from pathlib import Path

CONHECIDOS = {
    "npm", "npx", "pnpm", "yarn", "node", "bun", "deno", "dotnet", "python", "python3", "py", "pytest",
    "tox", "ruff", "mypy", "flake8", "make", "mvn", "mvnw", "./mvnw", "gradle", "gradlew", "./gradlew",
    "go", "cargo", "composer", "phpunit", "bundle", "rake", "rspec", "mix", "sbt", "eslint", "tsc",
}


def simples(texto):
    sem = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in sem if not unicodedata.combining(c)).lower().strip()


def lista_comandos(arquivo, tela, api):
    """[(secao, comando, linha)] e [linhas com campo do modelo por preencher]."""
    comandos, por_preencher, secao = [], [], None
    for linha in arquivo.read_text(encoding="utf-8-sig").splitlines():
        titulo = re.match(r"^#{2}\s+(.*)$", linha)
        if titulo:
            nome = simples(titulo.group(1))
            if nome.startswith("sempre"):
                secao = "sempre"
            elif nome.startswith("quando ha tela"):
                secao = "tela" if tela else None
            elif nome.startswith("quando ha api"):
                secao = "api" if api else None
            else:
                secao = None
            continue
        if secao is None or not re.match(r"^\s*[-*+]\s", linha):
            continue
        for trecho in re.findall(r"`([^`]+)`", linha):
            trecho = trecho.strip()
            if re.search(r"<[^>]*>", trecho):
                por_preencher.append(linha.strip())
                continue
            primeiro = trecho.split()[0] if trecho.split() else ""
            if primeiro in CONHECIDOS or (" " in trecho and "/" not in primeiro):
                comandos.append((secao, trecho, linha.strip()))
    return comandos, por_preencher


def roda(comando, raiz, limite):
    inicio = time.monotonic()
    try:
        p = subprocess.run(comando, cwd=raiz, shell=True, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=limite)
        return p.returncode, (p.stdout or "") + (p.stderr or ""), time.monotonic() - inicio
    except subprocess.TimeoutExpired as e:
        saida = (e.stdout or b"")
        saida = saida.decode("utf-8", "replace") if isinstance(saida, bytes) else saida
        return None, saida, time.monotonic() - inicio


def main():
    for fluxo in (sys.stdout, sys.stderr):
        fluxo.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Roda os comandos da definição de pronto do projeto.")
    ap.add_argument("projeto")
    ap.add_argument("--tela", action="store_true", help='inclui "Quando há tela"')
    ap.add_argument("--api", action="store_true", help='inclui "Quando há API ou banco"')
    ap.add_argument("--limite", type=int, default=600, help="segundos por comando (padrão 600)")
    ap.add_argument("--saida", help="grava a tabela neste arquivo, além de imprimir")
    a = ap.parse_args()

    raiz = Path(a.projeto).resolve()
    arquivo = raiz / "docs" / "projeto" / "definicao-de-pronto.md"
    if not arquivo.is_file():
        print(f"## Verificações executadas\n\nNenhuma verificação automática: {arquivo} não existe.")
        sys.exit(2)

    comandos, por_preencher = lista_comandos(arquivo, a.tela, a.api)
    if not comandos:
        motivo = "o arquivo tem campo do modelo por preencher" if por_preencher else \
            "a definição de pronto não declara comando"
        print(f"## Verificações executadas\n\nNenhuma verificação automática: {motivo}.")
        for l in por_preencher:
            print(f"- por preencher: {l}")
        sys.exit(2)

    linhas = ["## Verificações executadas", "", "| Comando | Código de saída | Resultado |", "|---|---|---|"]
    falhas = []
    for secao, cmd, _ in comandos:
        cod, saida, seg = roda(cmd, raiz, a.limite)
        if cod is None:
            linhas.append(f"| `{cmd}` | timeout | passou de {a.limite}s |")
            falhas.append((cmd, saida))
        elif cod == 0:
            linhas.append(f"| `{cmd}` | 0 | passou ({seg:.1f} s) |")
        else:
            linhas.append(f"| `{cmd}` | {cod} | FALHOU ({seg:.1f} s) |")
            falhas.append((cmd, saida))
    for cmd, saida in falhas:
        fim = "\n".join(saida.strip().splitlines()[-15:]) or "(sem saída)"
        linhas += ["", f"Final da saída de `{cmd}`:", "", "```", fim, "```"]
    for l in por_preencher:
        linhas.append(f"\nPor preencher na definição de pronto, não rodou: {l}")

    texto = "\n".join(linhas) + "\n"
    print(texto)
    if a.saida:
        Path(a.saida).write_text(texto, encoding="utf-8")
    sys.exit(1 if falhas else 0)


if __name__ == "__main__":
    main()
