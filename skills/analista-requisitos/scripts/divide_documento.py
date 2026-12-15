#!/usr/bin/env python3
"""Divide um documento grande em vários, sem perder nada.

Uso: python divide_documento.py <documento> <divisao.json>

divisao.json: lista de arquivos novos, com as linhas do original (começam em 1, fim incluído):
[
  {"arquivo": "docs/memoria/historico/agosto.md", "nota": "# Agosto\\n\\n> Histórico.", "linhas": [[1, 120]]},
  {"arquivo": "docs/projeto/roadmap.md", "nota": "# Roadmap", "linhas": [[121, 160], [300, 340]]}
]

Os caminhos partem da pasta atual. O original não é alterado. Nada é gravado se alguma linha
ficar de fora, aparecer duas vezes ou se um arquivo de destino já existir. No fim, remonta o
original a partir dos arquivos gravados e compara.
"""
import json
import sys
from pathlib import Path

FIM = "<!-- fim da nota; daqui para baixo, texto original -->\n\n"


def main():
    for fluxo in (sys.stdout, sys.stderr):
        fluxo.reconfigure(encoding="utf-8", errors="replace")
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    origem = Path(sys.argv[1])
    texto = origem.read_bytes().decode("utf-8-sig").replace("\r\n", "\n")
    linhas = texto.split("\n")
    linhas = [l + "\n" for l in linhas[:-1]] + ([linhas[-1]] if linhas[-1] else [])
    divisao = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8-sig"))

    vistas = [0] * len(linhas)
    for parte in divisao:
        for a, b in parte["linhas"]:
            if not 1 <= a <= b <= len(linhas):
                sys.exit(f"{parte['arquivo']}: faixa {a}-{b} fora do documento (1-{len(linhas)})")
            for i in range(a - 1, b):
                vistas[i] += 1
    for problema, nome in ((0, "fora da divisão"), (2, "repetidas")):
        ruins = [i + 1 for i, v in enumerate(vistas) if (v == 0 if problema == 0 else v > 1)]
        if ruins:
            sys.exit(f"Nada gravado. {len(ruins)} linhas {nome}, a primeira é a {ruins[0]}: {linhas[ruins[0] - 1].strip()[:80]!r}")
    destinos = [Path(p["arquivo"]) for p in divisao]
    if len({d.resolve() for d in destinos}) != len(destinos):
        sys.exit("Nada gravado. O mesmo arquivo aparece duas vezes na divisão; junte as faixas dele.")
    existentes = [str(d) for d in destinos if d.exists()]
    if existentes:
        sys.exit("Nada gravado. Já existe: " + ", ".join(existentes))

    for parte, destino in zip(divisao, destinos):
        destino.parent.mkdir(parents=True, exist_ok=True)
        corpo = "".join("".join(linhas[a - 1:b]) for a, b in parte["linhas"])
        destino.write_bytes((parte.get("nota", "").rstrip("\n") + "\n\n" + FIM + corpo).encode("utf-8"))

    pedacos = {}
    for parte, destino in zip(divisao, destinos):
        corpo = destino.read_bytes().decode("utf-8").split(FIM, 1)[1]
        pos = 0
        for a, b in parte["linhas"]:
            tamanho = sum(len(l) for l in linhas[a - 1:b])
            pedacos[a] = corpo[pos:pos + tamanho]
            pos += tamanho
        if pos != len(corpo):
            sys.exit(f"FALHOU: sobra texto em {destino}")
    if "".join(pedacos[k] for k in sorted(pedacos)) != texto:
        sys.exit("FALHOU: o texto remontado é diferente do original. Não substitua o original.")
    print(f"Idêntico ao original: {len(texto)} caracteres em {len(divisao)} arquivos.")


if __name__ == "__main__":
    main()
