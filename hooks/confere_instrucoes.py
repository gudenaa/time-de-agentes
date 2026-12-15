"""Hook PreToolUse (ferramenta Agent): confere as instruções antes de um agente do time começar.

Só age quando o briefing é do time, ou seja, quando cita docs/memoria/ ou começa com
"Você é o <papel> desta tarefa". Qualquer outro agente passa direto.

Confere no plano: critérios de aceite, fora de escopo e definição de pronto.
Para devs, confere também se cada tarefa do tech lead tem "Pronto quando".

Antes do QA e da segurança, confere também se o revisor aprovou e deixou a evidência das
verificações que rodou (tabela "Verificações executadas" da passagem dele).
Antes dos devs, confere se back e front não mexem nos mesmos arquivos quando trabalham em paralelo.

Confere presença e vagueza evidente. Não sabe dizer se um critério está certo.
Quando barra, registra o motivo em docs/memoria/registro-agentes.jsonl (veja registro_log.py).
"""
import json
import os
import re
import sys
import unicodedata
from pathlib import Path

import registro_log

VAZIOS = {
    "", "-", "...", "?", "a definir", "a combinar", "a preencher", "preencher", "definir",
    "definir depois", "depois", "pendente", "tbd", "todo", "n/a", "na", "nao se aplica",
}
NADA = re.compile(r"^(nenhum|nenhuma|nada|sem)\b")
VAGOS = re.compile(
    r"funcion\w* (corretamente|bem|direito|perfeitamente|normalmente|como esperado)"
    r"|^(deve )?funcionar\.?$|(tudo|sistema|tela) (ok|certo|funcionando)"
    r"|intuitiv|amigavel|facil de usar|boa experiencia|bonit|de forma adequada|adequadamente"
    r"|sem (erros|bugs|problemas)\.?$|^validar\b|^testar\b"
)
# Sinal de que o critério descreve uma situação concreta, mesmo usando palavra vaga.
CONCRETO = re.compile(r"\d|[\"'`“”]|\b(ao|quando|se|apos|depois de|com|sem) \w+.*[,:]")


def simples(texto):
    sem_acento = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in sem_acento if not unicodedata.combining(c)).lower().strip()


def ler(caminho):
    texto = caminho.read_text(encoding="utf-8-sig")
    return re.sub(r"<!--.*?-->", "", texto, flags=re.S)


def secao(texto, nome):
    """Conteúdo da seção '## <nome>' (nome é regex sem acento), ou None se não existir."""
    linhas, dentro = [], False
    for linha in texto.splitlines():
        titulo = re.match(r"^(#{1,2})\s+(.*)$", linha)
        if titulo:
            if dentro:
                break
            dentro = bool(re.match(nome, simples(titulo.group(2))))
            continue
        if dentro:
            linhas.append(linha)
    return "\n".join(linhas) if dentro or linhas else None


def itens(texto):
    """Itens de lista ou linhas soltas; linha recuada continua o item anterior."""
    saida = []
    for linha in texto.splitlines():
        if not linha.strip() or re.match(r"^\s*#{3,}\s", linha):
            continue
        marcador = re.match(r"^\s*(?:[-*+]|\d+[.)])(?:\s+|$)(?:\[[ xX]\]\s*)?(.*)$", linha)
        if marcador:
            saida.append(marcador.group(1).strip())
        elif saida and linha[0].isspace():
            saida[-1] += " " + linha.strip()
        else:
            saida.append(linha.strip())
    return saida


def vazio(item):
    texto = simples(item).strip("*_ ").rstrip(".")
    return texto in VAZIOS or texto.startswith("a definir") or bool(re.fullmatch(r"<[^>]*>", texto))


def so_nada(item, palavras=2):
    """"Nenhum", "nada a mais": diz que não há nada, sem explicar."""
    texto = simples(item)
    return bool(NADA.match(texto)) and len(texto.split()) <= palavras


def achar(prompt, cwd, pasta, sufixo=""):
    """Arquivos de docs/memoria/<pasta>/ citados no briefing: lista de (texto citado, Path ou None)."""
    texto = prompt.replace("\\", "/")
    padrao = rf"docs/memoria/{pasta}/[^\s\"'`<>()\[\]]*{sufixo}[^\s\"'`<>()\[\]]*\.md"
    achados = {}
    for m in re.finditer(padrao, texto):
        relativo = m.group(0)
        candidatos = []
        linha = texto[texto.rfind("\n", 0, m.start()) + 1 : m.start()]
        absoluto = re.search(r"(?:[A-Za-z]:/|(?<![\w.])/)[^\"'`<>]*$", linha)
        if absoluto:
            candidatos.append(Path(absoluto.group(0) + relativo))
        bases = [Path(cwd), *Path(cwd).parents]
        if os.environ.get("CLAUDE_PROJECT_DIR"):
            bases.append(Path(os.environ["CLAUDE_PROJECT_DIR"]))
        candidatos += [b / relativo for b in bases]
        achados[relativo] = next((c for c in candidatos if c.is_file()), None)
    return list(achados.items())


def confere_plano(caminho):
    texto = ler(caminho)
    if re.search(r"^.*\bstatus:\s*conclu", simples(texto), flags=re.M):
        return []  # plano antigo citado como referência
    faltas = []

    criterios = secao(texto, r"criterios? de aceit")
    lista = itens(criterios or "")
    if not lista or any(vazio(i) or so_nada(i) for i in lista):
        faltas.append(
            "Critérios de aceite: falta preencher. Cada um precisa dizer a ação e o resultado esperado."
        )
    else:
        for item in lista:
            s = simples(item)
            if VAGOS.search(s) and not CONCRETO.search(s):
                faltas.append(
                    f'Critério de aceite vago: "{item}". Diga a ação e o resultado que dá para verificar.'
                )

    lista = itens(secao(texto, r"fora d[eo] escopo") or "")
    if not lista or any(vazio(i) for i in lista):
        faltas.append('Fora de escopo: falta preencher. Se nada fica de fora, escreva "Nenhum: <motivo>".')
    elif any(so_nada(i, 3) for i in lista):
        faltas.append('Fora de escopo: "nenhum" precisa do motivo, ex.: "Nenhum: <motivo>".')

    pronto = secao(texto, r"definicao de pronto")
    lista = itens(pronto or "")
    if not lista or any(vazio(i) for i in lista):
        faltas.append(
            "Definição de pronto: falta preencher. Aponte docs/projeto/definicao-de-pronto.md "
            "e acrescente o que for específico desta tarefa."
        )
    elif "definicao-de-pronto.md" in pronto:
        raiz = caminho.parents[3]  # <projeto>/docs/memoria/planos/<arquivo>
        geral = raiz / "docs" / "projeto" / "definicao-de-pronto.md"
        if not geral.is_file():
            faltas.append(
                "Definição de pronto: o plano aponta docs/projeto/definicao-de-pronto.md, mas o arquivo "
                "não existe. Crie com o modelo de references/registro.md da analista-requisitos."
            )
        else:
            regras = [l for l in ler(geral).splitlines() if re.match(r"^\s*[-*+]\s", l)]
            conteudo = itens("\n".join(regras))
            if not conteudo or any(vazio(i) or re.search(r"<[^>]*\s[^>]*>", i) for i in conteudo):
                faltas.append(
                    "Definição de pronto: docs/projeto/definicao-de-pronto.md está vazio ou com campo "
                    "do modelo por preencher."
                )
    elif all(so_nada(i, 3) for i in lista):
        faltas.append("Definição de pronto: não pode ser vazia; toda tarefa tem uma.")
    return faltas


def confere_tarefas(caminho):
    texto = secao(ler(caminho), r"tarefas")
    blocos = re.split(r"^###\s+", texto or "", flags=re.M)[1:]
    if not blocos:
        return ['Tarefas: a passagem do tech lead não tem tarefas em "## Tarefas" (### B1, ### F1...).']
    faltas = []
    for bloco in blocos:
        nome = re.split(r"\s*·|\n", bloco.strip())[0].strip()
        achado = re.search(r"pronto quando:\**[ \t]*(.*(?:\n[ \t]+\S.*)*)", bloco, flags=re.I)
        partes = itens(achado.group(1)) if achado else []
        if not partes or any(vazio(p) for p in partes):
            faltas.append(f'Tarefa {nome}: falta o "Pronto quando", com um comando ou teste que comprova.')
    return faltas + confere_paralelo(blocos)


def caminhos_da_tarefa(bloco):
    """Caminhos citados no campo "Arquivos:" de uma tarefa (sem o "— criar | alterar")."""
    achado = re.search(r"^[ \t]*[-*]?[ \t]*arquivos?:\**[ \t]*(.*(?:\n[ \t]+\S.*)*)", bloco, flags=re.I | re.M)
    saida = set()
    for parte in itens(achado.group(1)) if achado else []:
        for caminho in parte.split(","):
            caminho = re.split(r"\s+[—–-]\s+", caminho)[0].strip().strip("`*").replace("\\", "/").lower().rstrip("/")
            if caminho and not vazio(caminho):
                saida.add(caminho)
    return saida


def confere_paralelo(blocos):
    """Back e front em paralelo não podem mexer no mesmo arquivo: um dev sobrescreveria o outro."""
    lados = {"B": set(), "F": set()}
    sem_arquivos = []
    for bloco in blocos:
        nome = re.split(r"\s*·|\n", bloco.strip())[0].strip()
        if not re.match(r"[BF]\d", nome, flags=re.I):
            continue
        achados = caminhos_da_tarefa(bloco)
        if not achados:
            sem_arquivos.append(nome)
        lados[nome[0].upper()].update(achados)
        lados.setdefault("tem" + nome[0].upper(), True)
    if not (lados.get("temB") and lados.get("temF")):
        return []  # só um lado trabalha: nada para cruzar
    faltas = [f'Tarefa {n}: com back e front em paralelo, falta o campo "Arquivos" com os caminhos que ela toca.'
              for n in sem_arquivos]
    for b in sorted(lados["B"]):
        for f in sorted(lados["F"]):
            if b == f or b.startswith(f + "/") or f.startswith(b + "/"):
                faltas.append(
                    f"Back e front mexem no mesmo arquivo: {b}. Cada arquivo tem um dono só: "
                    "o tech lead deve atribuí-lo a uma tarefa, ou criar uma tarefa de integração depois das duas."
                )
    return faltas


def confere_revisor(plano):
    """QA e segurança só entram depois do revisor aprovar, com a evidência do que ele rodou."""
    if re.search(r"ficaram de fora:[^\n]*\brevisor", simples(ler(plano))):
        return []  # a analista registrou no plano que o revisor não entra nesta tarefa
    passagem = plano.parents[1] / "passagens" / f"{plano.stem}-revisor.md"
    if not passagem.is_file():
        return [f"O revisor ainda não passou por esta tarefa: falta docs/memoria/passagens/{passagem.name}. "
                "QA e segurança vêm depois dele."]
    texto = ler(passagem)
    if not re.search(r"^status:\s*aprovado\s*$", simples(texto), flags=re.M):
        return [f"O revisor ainda não aprovou (docs/memoria/passagens/{passagem.name}). "
                "Devolva os problemas ao dev e chame o revisor de novo."]
    secao_v = secao(texto, r"verificacoes executadas") or ""
    linhas = re.findall(r"^\|\s*`[^`]+`\s*\|\s*(\d+|timeout)\s*\|", secao_v, flags=re.M)
    sem = re.search(r"nenhuma verificacao automatica:\s*\S", simples(secao_v))
    if not linhas and not sem:
        return [f"A passagem do revisor (docs/memoria/passagens/{passagem.name}) não tem a evidência das verificações: "
                'falta a seção "## Verificações executadas" com cada comando e o código de saída '
                '(gere com verifica.py) ou "Nenhuma verificação automática: <motivo>".']
    if any(c != "0" for c in linhas):
        return ["O revisor aprovou, mas a tabela de verificações dele tem comando que falhou. "
                "Um revisor não aprova com verificação vermelha: chame-o de novo."]
    return []


def contexto_do_time(entrada):
    """Papel, plano e raiz do projeto de uma chamada do time; None se o agente não é do time."""
    prompt = (entrada.get("tool_input") or {}).get("prompt") or ""
    cwd = entrada.get("cwd") or os.getcwd()
    papel = re.search(r"voce e [oa] (.{1,40}?) desta tarefa", simples(prompt))
    planos = achar(prompt, cwd, "planos")
    if not papel and not planos:
        return None
    citado, caminho = next(((c, p) for c, p in planos if p), (planos[0][0] if planos else None, None))
    return {"papel": papel.group(1) if papel else None, "plano": citado,
            "raiz": registro_log.raiz_do_projeto(cwd, caminho)}


def confere(entrada):
    prompt = (entrada.get("tool_input") or {}).get("prompt") or ""
    cwd = entrada.get("cwd") or os.getcwd()
    s = simples(prompt)
    papel = re.search(r"voce e [oa] (.{1,40}?) desta tarefa", s)
    planos = achar(prompt, cwd, "planos")
    if not papel and not planos:
        return []

    if not planos:
        return ["O briefing não cita o plano (docs/memoria/planos/<arquivo>.md). Grave o plano e cite o caminho."]
    faltas = []
    for citado, caminho in planos:
        if caminho is None:
            faltas.append(f"O plano citado não existe: {citado}")
        else:
            faltas += confere_plano(caminho)

    if papel and re.match(r"dev\b|desenvolvedor", papel.group(1)):
        for citado, caminho in achar(prompt, cwd, "passagens", "tech-lead"):
            if "viabilidade" in citado:
                continue
            if caminho is None:
                faltas.append(f"A passagem do tech lead não existe: {citado}")
            else:
                faltas += confere_tarefas(caminho)

    if papel and re.match(r"qa\b|seguranca|qualidade|responsavel por seguranca", papel.group(1)):
        for _, caminho in planos:
            if caminho is not None:
                faltas += confere_revisor(caminho)
    return faltas


def main():
    entrada = json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))
    faltas = confere(entrada)
    if not faltas:
        return
    ctx = contexto_do_time(entrada)
    if ctx:
        registro_log.registrar(ctx["raiz"], evento="barrado", papel=ctx["papel"], plano=ctx["plano"], motivos=faltas)
    motivo = (
        "Agente não iniciado: as instruções estão incompletas.\n- "
        + "\n- ".join(faltas)
        + "\n\nCorrija e chame de novo. O que for dúvida de requisito, pergunte ao usuário: "
        "não invente conteúdo só para passar. O que for de tarefa, retome o mesmo tech lead."
    )
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": motivo,
        }
    }))


if __name__ == "__main__":
    main()
