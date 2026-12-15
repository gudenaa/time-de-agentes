#!/usr/bin/env python3
"""Valida um bundle de previews antes de subir pro Claude Design.

Checa o que quebra silenciosamente depois de subir: card sem marcador
`@dsCard`, request externo que a preview nao vai conseguir carregar, arquivo
fino demais pra ser um card util, variantes que renderizam identicas (o
defeito mais comum de kit gerado automaticamente) e bloco de tokens
divergindo entre arquivos.

Uso:
    python validar_bundle.py <dir-do-bundle> [--json <caminho>]

Grava `.render-check.json` no diretorio do bundle e devolve os contadores no
formato que `DesignSync method=report_validate` espera. Sai com codigo 1 se
houver qualquer `bad` -- conserte e rode de novo.

Convencoes que o validador assume (documentadas em references/claude-design.md):
  - primeira linha de cada preview:  <!-- @dsCard group="..." -->
  - variantes marcadas com:          data-variante="primario"
  - estados marcados com:            data-estado="foco"
Elas existem pra que a checagem seja possivel sem renderizar nada.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

# ---------------------------------------------------------------- limiares

# Arquivo abaixo disso quase nunca e um card util -- e um placeholder.
BYTES_MINIMOS = 1200
ELEMENTOS_MINIMOS = 12
# Um componente sem pelo menos isto nao esta mostrando o sistema, so um exemplo.
VARIANTES_MINIMAS = 3
ESTADOS_MINIMOS = 3
# Uma tela e a pagina inteira, do cabecalho ao rodape, em largura de viewport
# real. Contar elementos nao serve pra distinguir tela de recorte: um estado
# vazio e legitimamente esparso e um recorte do topo pode ser denso. O sinal
# direto e a largura declarada -- uma tela fixa a viewport (390, 1280, 1440),
# uma folha de especime flui com a janela.
BYTES_MINIMOS_TELA = 4500
LARGURA_VIEWPORT_MINIMA = 360
RE_LARGURA = re.compile(r"width\s*:\s*(\d{3,4})px")

RE_DSCARD = re.compile(r"<!--\s*@dsCard\b[^>]*-->")
RE_GROUP = re.compile(r'group\s*=\s*"([^"]*)"')
RE_EXTERNO = re.compile(
    r"""(?:src|href)\s*=\s*["'](?:https?:)?//|url\(\s*["']?(?:https?:)?//""",
    re.IGNORECASE,
)
RE_ROOT = re.compile(r":root\s*\{(.*?)\}", re.DOTALL)
RE_ESPACO = re.compile(r"\s+")


VAZIOS = {"area", "base", "br", "col", "embed", "hr", "img", "input",
          "link", "meta", "param", "source", "track", "wbr"}


class Coletor(HTMLParser):
    """Conta elementos e junta a assinatura visual estatica de cada variante.

    A assinatura precisa cobrir tudo que muda a aparencia: as classes e o
    style do proprio elemento, o `data-estado` (porque `[data-estado=...]`
    e um seletor que estiliza), e a mesma tripla de cada descendente -- a
    cor de uma variante costuma estar num filho, nao na raiz. Sem a
    subarvore, o validador acusa variantes legitimas e vira ruido, que e
    pior do que nao checar.
    """

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.elementos = 0
        self.variantes: list[tuple[str, str]] = []  # (rotulo, assinatura)
        self.estados: set[str] = set()
        self.tem_style = False
        self.texto_visivel: list[str] = []
        self._ignorando = 0
        self._pilha: list[dict] = []   # elementos abertos
        self._abertas: list[dict] = []  # frames de variante em captura

    @staticmethod
    def _descritor(tag: str, d: dict[str, str]) -> str:
        classes = " ".join(sorted(d.get("class", "").split()))
        estilo = RE_ESPACO.sub(" ", d.get("style", "")).strip().rstrip(";")
        estado = d.get("data-estado") or d.get("data-state") or ""
        return f"{tag}|{classes}|{estilo}|{estado}"

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.elementos += 1
        d = {k.lower(): (v or "") for k, v in attrs}

        if tag == "style":
            self.tem_style = True
        if tag in ("style", "script"):
            self._ignorando += 1

        descritor = self._descritor(tag, d)
        for frame in self._abertas:
            frame["partes"].append(descritor)

        estado = d.get("data-estado") or d.get("data-state")
        if estado:
            self.estados.add(estado)

        rotulo = d.get("data-variante") or d.get("data-variant")
        frame = None
        if rotulo is not None:
            frame = {"rotulo": rotulo, "partes": [descritor]}
            self._abertas.append(frame)

        if tag not in VAZIOS:
            self._pilha.append({"tag": tag, "frame": frame})
        elif frame is not None:
            self._fechar(frame)

    def handle_startendtag(self, tag, attrs) -> None:
        d = {k.lower(): (v or "") for k, v in attrs}
        self.elementos += 1
        descritor = self._descritor(tag, d)
        for f in self._abertas:
            f["partes"].append(descritor)
        estado = d.get("data-estado") or d.get("data-state")
        if estado:
            self.estados.add(estado)
        rotulo = d.get("data-variante") or d.get("data-variant")
        if rotulo is not None:
            self._fechar({"rotulo": rotulo, "partes": [descritor]})

    def _fechar(self, frame: dict) -> None:
        if frame in self._abertas:
            self._abertas.remove(frame)
        self.variantes.append((frame["rotulo"], " >> ".join(frame["partes"])))

    def handle_endtag(self, tag: str) -> None:
        if tag in ("style", "script") and self._ignorando:
            self._ignorando -= 1
        for i in range(len(self._pilha) - 1, -1, -1):
            if self._pilha[i]["tag"] == tag:
                for aberto in self._pilha[i:]:
                    if aberto["frame"] is not None:
                        self._fechar(aberto["frame"])
                del self._pilha[i:]
                return

    def close(self) -> None:  # type: ignore[override]
        super().close()
        for aberto in self._pilha:
            if aberto["frame"] is not None:
                self._fechar(aberto["frame"])
        self._pilha.clear()

    def handle_data(self, data: str) -> None:
        if not self._ignorando and data.strip():
            self.texto_visivel.append(data.strip())


def hash_tokens(fonte: str) -> str | None:
    """Hash do primeiro bloco :root, normalizado, pra comparar entre arquivos."""
    m = RE_ROOT.search(fonte)
    if not m:
        return None
    corpo = RE_ESPACO.sub(" ", m.group(1)).strip()
    return hashlib.sha256(corpo.encode("utf-8")).hexdigest()[:12]


def analisar(caminho: Path, raiz: Path) -> dict:
    rel = caminho.relative_to(raiz).as_posix()
    fonte = caminho.read_text(encoding="utf-8", errors="replace")
    primeira = fonte.lstrip().splitlines()[0] if fonte.strip() else ""

    erros: list[str] = []
    avisos: list[str] = []

    if not RE_DSCARD.match(primeira.strip()):
        erros.append("primeira linha nao e o marcador <!-- @dsCard group=\"...\" -->")
        grupo = None
    else:
        g = RE_GROUP.search(primeira)
        grupo = g.group(1) if g else None
        if not grupo:
            erros.append("marcador @dsCard sem atributo group")

    if "<html" not in fonte.lower() and "<!doctype" not in fonte.lower():
        erros.append("nao e um documento HTML completo (falta <!doctype>/<html>)")

    for achado in RE_EXTERNO.findall(fonte):
        erros.append("referencia externa: a preview e autocontida, nada de CDN/host remoto")
        break

    c = Coletor()
    c.feed(fonte)
    c.close()

    if not c.tem_style:
        avisos.append("sem <style> inline -- o preview esta sem estilo proprio?")

    fino = False
    tamanho = len(fonte.encode("utf-8"))
    if tamanho < BYTES_MINIMOS or c.elementos < ELEMENTOS_MINIMOS:
        fino = True
        avisos.append(f"fino: {tamanho}B / {c.elementos} elementos")

    if rel.startswith("telas/"):
        larguras = [int(n) for n in RE_LARGURA.findall(fonte)]
        if not any(l >= LARGURA_VIEWPORT_MINIMA for l in larguras):
            fino = True
            avisos.append(
                "tela sem largura de viewport declarada (>=360px): isto e uma folha de "
                "especime, nao uma tela. Fixe 390 / 1280 / 1440 e monte a rota inteira"
            )
        if tamanho < BYTES_MINIMOS_TELA:
            fino = True
            avisos.append(
                f"tela incompleta: {tamanho}B. Uma tela vai do cabecalho ao rodape, com "
                "o conteudo que a rota real renderiza"
            )

    e_componente = rel.startswith("componentes/")
    if e_componente:
        if len(c.variantes) < VARIANTES_MINIMAS:
            fino = True
            avisos.append(
                f"so {len(c.variantes)} variantes marcadas (minimo {VARIANTES_MINIMAS}); "
                "marque com data-variante=\"...\""
            )
        if len(c.estados) < ESTADOS_MINIMOS:
            fino = True
            avisos.append(
                f"so {len(c.estados)} estados marcados (minimo {ESTADOS_MINIMOS}: "
                "repouso, foco, carregando, erro, desabilitado...)"
            )

    # Variantes que renderizam identicas: mesma assinatura estatica, rotulo
    # diferente. Quase sempre significa que a variante foi rotulada e nao
    # desenhada.
    vistas: dict[str, str] = {}
    identicas: list[str] = []
    for rotulo, assinatura in c.variantes:
        anterior = vistas.get(assinatura)
        if anterior is not None and anterior != rotulo:
            identicas.append(f"{anterior} == {rotulo}")
        else:
            vistas.setdefault(assinatura, rotulo)
    if identicas:
        avisos.append("variantes visualmente identicas: " + "; ".join(identicas))

    return {
        "path": rel,
        "group": grupo,
        "bytes": tamanho,
        "elementos": c.elementos,
        "variantes": len(c.variantes),
        "estados": sorted(c.estados),
        "variantesIdenticas": identicas,
        "tokensHash": hash_tokens(fonte),
        "erros": erros,
        "avisos": avisos,
        "bad": bool(erros),
        "thin": fino,
    }


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("bundle", type=Path)
    p.add_argument("--json", type=Path, default=None)
    args = p.parse_args()

    raiz: Path = args.bundle.resolve()
    if not raiz.is_dir():
        print(f"nao e um diretorio: {raiz}", file=sys.stderr)
        return 2

    arquivos = sorted(f for f in raiz.rglob("*.html") if not f.name.startswith("_"))
    if not arquivos:
        print(f"nenhum .html em {raiz}", file=sys.stderr)
        return 2

    relatorios = [analisar(f, raiz) for f in arquivos]

    # Bloco de tokens divergente entre arquivos: sintoma de bundle montado a
    # mao, e a origem de "no preview do botao a cor e outra".
    hashes: dict[str, list[str]] = {}
    for r in relatorios:
        if r["tokensHash"]:
            hashes.setdefault(r["tokensHash"], []).append(r["path"])
    tokens_divergentes = len(hashes) > 1

    saida = args.json or (raiz / ".render-check.json")
    anterior = {}
    if saida.exists():
        try:
            anterior = json.loads(saida.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            anterior = {}

    counts = {
        "total": len(relatorios),
        "bad": sum(1 for r in relatorios if r["bad"]),
        "thin": sum(1 for r in relatorios if r["thin"]),
        "variantsIdentical": sum(len(r["variantesIdenticas"]) for r in relatorios),
        "iterations": int(anterior.get("counts", {}).get("iterations", 0)) + 1,
    }

    resultado = {
        "counts": counts,
        "tokensDivergentes": tokens_divergentes,
        "gruposTokens": hashes if tokens_divergentes else {},
        "arquivos": relatorios,
    }
    saida.write_text(json.dumps(resultado, ensure_ascii=False, indent=2), encoding="utf-8")

    for r in relatorios:
        if not r["erros"] and not r["avisos"]:
            continue
        print(f"\n{r['path']}")
        for e in r["erros"]:
            print(f"  ERRO   {e}")
        for a in r["avisos"]:
            print(f"  aviso  {a}")

    if tokens_divergentes:
        print("\nERRO   bloco :root divergente entre arquivos:")
        for h, paths in hashes.items():
            print(f"  {h}: {', '.join(paths)}")

    print(
        f"\ntotal={counts['total']}  bad={counts['bad']}  thin={counts['thin']}  "
        f"variantsIdentical={counts['variantsIdentical']}  iterations={counts['iterations']}"
    )
    print(f"-> {saida}")

    return 1 if (counts["bad"] or tokens_divergentes) else 0


if __name__ == "__main__":
    raise SystemExit(main())
