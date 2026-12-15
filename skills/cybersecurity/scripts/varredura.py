#!/usr/bin/env python3
"""Varredura local de segredos e arquivos perigosos. Só leitura no projeto.

Uso: python varredura.py <projeto> [--historico] [--internet] [--saida <pasta>]

- Funciona só com o Python. Usa gitleaks, trufflehog, npm, pnpm, pip-audit, dotnet, osv-scanner e trivy
  apenas se já estiverem instalados; nunca instala nada.
- Mascara todo segredo e grava o resultado fora do projeto.
- Nunca testa se uma chave encontrada funciona.
- --internet libera as ferramentas que enviam nomes e versões de pacotes para fora.
- --historico procura também nos commits antigos (pode demorar).
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

PULAR = {".git", "node_modules", "vendor", ".venv", "venv", "dist", "build", "target", ".next",
         "__pycache__", ".gradle", ".idea", "coverage", "graphify-out"}
MAXIMO = 1_000_000
TRAVAS = {"package-lock.json", "yarn.lock", "pnpm-lock.yaml", "poetry.lock", "cargo.lock", "go.sum", "composer.lock"}

SO_CONFIG = "segredo em configuração"
# (tipo, regex; o grupo 1 é o segredo)
PADROES = [(n, re.compile(p)) for n, p in [
    ("chave privada", r"(-----BEGIN (?:[A-Z]+ )*PRIVATE KEY(?: BLOCK)?-----)"),
    ("chave AWS", r"\b((?:AKIA|ASIA)[0-9A-Z]{16})\b"),
    ("token GitHub", r"\b(gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{50,})\b"),
    ("token GitLab", r"\b(glpat-[A-Za-z0-9_-]{20,})"),
    ("chave Google", r"\b(AIza[0-9A-Za-z_-]{35})"),
    ("token Slack", r"\b(xox[abprs]-[0-9A-Za-z-]{10,})"),
    ("chave Stripe", r"\b((?:sk|rk)_(?:live|test)_[0-9A-Za-z]{16,})"),
    ("chave de IA", r"\b(sk-(?:ant-|proj-)?[A-Za-z0-9_-]{24,})"),
    ("token JWT", r"\b(eyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,})"),
    ("senha em endereço", r"\b[a-z][a-z0-9+.-]{2,20}://[^\s:/@\"'`]{1,80}:([^\s@/\"'`]{3,200})@"),
    ("segredo no código", r"(?i)(?:senha|password|passwd|pwd|secret|segredo|token|api[_-]?key|access[_-]?key|private[_-]?key)"
                          r"[\"']?\s*(?::|=>|=)\s*[\"'`]([^\"'`\s]{8,})[\"'`]"),
    (SO_CONFIG, r"(?i)^\s*(?:export\s+)?[A-Z0-9_.-]*(?:SENHA|PASSWORD|PASSWD|SECRET|TOKEN|API_?KEY|ACCESS_?KEY|PRIVATE_?KEY)"
                r"[A-Z0-9_.-]*\s*[=:]\s*([^\s\"'#$<{][^\s\"'#]{7,})\s*$"),
]]
EXEMPLO = re.compile(r"(?i)exempl|example|changeme|change_me|your[_-]|seu[_-]|sua[_-]|placeholder|xxxx|\*\*\*|^<.*>$|^\$|\$\{|\{\{"
                     r"|process\.env|os\.environ|getenv|^(?:string|undefined|null|true|false|password|senha)$")
PERIGOSOS = re.compile(r"(?i)^(?:\.env(?:\..+)?|.*\.(?:pem|key|p12|pfx|jks|keystore|kdbx|ppk|dump|bak)|id_(?:rsa|dsa|ecdsa|ed25519)"
                       r"|credentials(?:\.json)?|service[-_]?account.*\.json|.*(?:dump|backup).*\.sql|\.npmrc|\.pypirc|\.netrc)$")
MODELO_ENV = re.compile(r"(?i)^\.env\.(?:example|exemplo|sample|template|dist)$")


def mascara(valor):
    if valor.startswith("-----BEGIN"):
        return valor
    return f"{valor[:4]}**** ({len(valor)} caracteres)" if len(valor) >= 12 else f"**** ({len(valor)} caracteres)"


def mascara_texto(texto):
    for _, padrao in PADROES:
        texto = padrao.sub(lambda m: m.group(0).replace(m.group(1), mascara(m.group(1))), texto)
    return texto


def executar(cmd, cwd, limite=300):
    try:
        p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=limite)
        return p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired:
        return None, "", f"passou de {limite}s"
    except OSError as e:
        return None, "", str(e)


def achados_na_linha(linha, configuracao):
    vistos = set()
    for tipo, padrao in PADROES:
        if tipo == SO_CONFIG and not configuracao:
            continue
        for m in padrao.finditer(linha):
            valor = m.group(1)
            if EXEMPLO.search(valor) or any(valor in v or v in valor for v in vistos):
                continue
            vistos.add(valor)
            yield tipo, valor


def eh_config(nome):
    n = nome.lower()
    return n.startswith(".env") or n.endswith((".env", ".ini", ".cfg", ".conf", ".properties", ".yml", ".yaml", ".toml", ".tfvars"))


def arquivos(raiz):
    for pasta, subpastas, nomes in os.walk(raiz):
        subpastas[:] = [s for s in subpastas if s not in PULAR]
        for nome in nomes:
            yield Path(pasta) / nome


def varre_arquivos(raiz):
    segredos, perigosos, pulados = [], [], 0
    for arq in arquivos(raiz):
        rel = arq.relative_to(raiz).as_posix()
        if PERIGOSOS.match(arq.name) and not MODELO_ENV.match(arq.name):
            perigosos.append(rel)
        if arq.name.lower() in TRAVAS or arq.is_symlink():
            continue
        try:
            if arq.stat().st_size > MAXIMO:
                pulados += 1
                continue
            dados = arq.read_bytes()
        except OSError:
            pulados += 1
            continue
        if b"\0" in dados[:4096]:
            continue
        config = eh_config(arq.name)
        for n, linha in enumerate(dados.decode("utf-8", "replace").splitlines(), 1):
            for tipo, valor in achados_na_linha(linha[:5000], config):
                segredos.append({"tipo": tipo, "arquivo": rel, "linha": n, "valor": mascara(valor)})
    return segredos, perigosos, pulados


def varre_historico(raiz):
    achados, commit, arquivo, vistos = [], "", "", set()
    cod, saida, erro = executar(["git", "log", "--all", "-p", "--unified=0", "--no-color", "--no-ext-diff",
                                 "--no-textconv", "--format=commit %h %as"], raiz, 600)
    if cod != 0:
        return None, mascara_texto(erro.strip())[:200]
    for linha in saida.splitlines():
        if linha.startswith("commit "):
            commit = linha[7:]
        elif linha.startswith("+++ "):
            arquivo = linha[6:] if linha.startswith("+++ b/") else ""
        elif linha.startswith("+") and arquivo and Path(arquivo).name.lower() not in TRAVAS \
                and not PULAR.intersection(Path(arquivo).parts):
            for tipo, valor in achados_na_linha(linha[1:5000], eh_config(Path(arquivo).name)):
                if (arquivo, valor) not in vistos:
                    vistos.add((arquivo, valor))
                    achados.append({"tipo": tipo, "arquivo": arquivo, "commit": commit, "valor": mascara(valor)})
    return achados, ""


def ferramentas(raiz, git, internet, saida):
    nomes = {a.name.lower() for a in arquivos(raiz)}
    todos = list(arquivos(raiz))
    dotnet = next((a for a in todos if a.suffix == ".sln"), None) or next((a for a in todos if a.suffix == ".csproj"), None)
    # (nome, programa, argumentos, se aplica, usa internet)
    lista = [
        ("gitleaks", "gitleaks", ["detect", "--source", str(raiz), "--no-banner", "--redact", "-v"] + ([] if git else ["--no-git"]), True, False),
        ("trufflehog", "trufflehog", ["filesystem", str(raiz), "--json", "--no-verification", "--no-update"], True, False),
        ("npm audit", "npm", ["audit", "--json"], (raiz / "package-lock.json").is_file(), True),
        ("pnpm audit", "pnpm", ["audit", "--json"], (raiz / "pnpm-lock.yaml").is_file(), True),
        ("dotnet vulnerable", "dotnet", ["list", str(dotnet), "package", "--vulnerable", "--include-transitive"], dotnet is not None, True),
        ("pip-audit", "pip-audit", ["-r", "requirements.txt", "--disable-pip", "--no-deps", "-f", "json"], (raiz / "requirements.txt").is_file(), True),
        ("osv-scanner", "osv-scanner", ["-r", str(raiz)], bool(nomes & TRAVAS), True),
        ("trivy", "trivy", ["fs", "--scanners", "vuln,misconfig", str(raiz)], True, True),
    ]
    resumo = []
    for nome, programa, args, aplica, rede in lista:
        caminho = shutil.which(programa)
        if not aplica:
            resumo.append((nome, "não se aplica a este projeto"))
        elif not caminho:
            resumo.append((nome, "não instalada: conferir à mão"))
        elif rede and not internet:
            resumo.append((nome, "não rodou: precisa de --internet (envia nomes e versões de pacotes)"))
        else:
            cod, out, err = executar([caminho, *args], raiz)
            if nome == "trufflehog":  # a saída original traz o segredo inteiro
                linhas = []
                for texto in out.splitlines():
                    try:
                        d = json.loads(texto)
                    except ValueError:
                        continue
                    if "DetectorName" in d:
                        linhas.append(json.dumps({"tipo": d["DetectorName"], "onde": d.get("SourceMetadata", {}).get("Data", {})}))
                out = "\n".join(linhas)
            destino = saida / (nome.replace(" ", "-") + ".txt")
            destino.write_text(mascara_texto(out + ("\n--- mensagens ---\n" + err if err else "")), encoding="utf-8")
            resumo.append((nome, f"falhou: {mascara_texto(err.strip())[:150]}" if cod is None
                           else f"rodou (código {cod}): {destino}"))
    return resumo


def main():
    for fluxo in (sys.stdout, sys.stderr):
        fluxo.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Varredura local de segredos e arquivos perigosos.")
    ap.add_argument("projeto")
    ap.add_argument("--historico", action="store_true")
    ap.add_argument("--internet", action="store_true")
    ap.add_argument("--saida")
    a = ap.parse_args()
    raiz = Path(a.projeto).resolve()
    if not raiz.is_dir():
        sys.exit(f"Pasta não encontrada: {raiz}")
    if a.saida:
        saida = Path(a.saida).resolve()
        if saida == raiz or raiz in saida.parents:
            sys.exit("A saída precisa ficar fora do projeto, para não ir parar no git.")
        saida.mkdir(parents=True, exist_ok=True)
    else:
        saida = Path(tempfile.mkdtemp(prefix="varredura-"))

    cod, _, _ = executar(["git", "rev-parse", "--is-inside-work-tree"], raiz)
    git = cod == 0
    segredos, perigosos, pulados = varre_arquivos(raiz)
    rastreados = set()
    if git:
        _, out, _ = executar(["git", "ls-files", "-z"], raiz)
        rastreados = set(out.split("\0"))

    def situacao(arquivo):
        if not git:
            return "projeto sem git"
        if arquivo in rastreados:
            return "ESTÁ NO GIT"
        c, _, _ = executar(["git", "check-ignore", "-q", arquivo], raiz)
        return "ignorado pelo git" if c == 0 else "fora do git, mas NÃO está no .gitignore"

    print(f"Projeto: {raiz}\n\n## Segredos nos arquivos: {len(segredos)}")
    for s in segredos:
        s["situacao"] = situacao(s["arquivo"])
        print(f"- {s['tipo']}: {s['arquivo']}:{s['linha']} [{s['situacao']}] {s['valor']}")
    print(f"\n## Arquivos que não deveriam ir para o git: {len(perigosos)}")
    for p in perigosos:
        print(f"- {p}: {situacao(p)}")

    historico = None
    if git and a.historico:
        historico, erro = varre_historico(raiz)
        print(f"\n## Segredos no histórico do git: {len(historico) if historico is not None else 'falhou: ' + erro}")
        for s in historico or []:
            print(f"- {s['tipo']}: {s['arquivo']} (commit {s['commit']}) {s['valor']}")
    elif git:
        print("\n## Histórico do git: não verificado (use --historico)")

    resumo = ferramentas(raiz, git, a.internet, saida)
    print("\n## Outras ferramentas")
    for nome, estado in resumo:
        print(f"- {nome}: {estado}")
    if pulados:
        print(f"\n{pulados} arquivo(s) acima de 1 MB ou sem leitura não foram verificados.")
    (saida / "varredura.json").write_text(json.dumps(
        {"segredos": segredos, "perigosos": perigosos, "historico": historico, "ferramentas": resumo},
        ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nResultado (mascarado): {saida}\nNada achado não quer dizer seguro: isto não vê permissão nem regra de negócio.")


if __name__ == "__main__":
    main()
