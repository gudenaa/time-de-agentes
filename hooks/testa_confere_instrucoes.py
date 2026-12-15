"""Testes do hook. Rodar: python testa_confere_instrucoes.py"""
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOOK = Path(__file__).with_name("confere_instrucoes.py")
CITA = "- Definição geral: docs/projeto/definicao-de-pronto.md\n- Desta tarefa: nada a mais"
CRITERIO = "- Ao salvar sem data, aparece 'Informe a data' e nada é gravado"


class Hook(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="projeto com espaço ")
        self.raiz = Path(self.tmp.name)
        for p in ("docs/memoria/planos", "docs/memoria/passagens", "docs/projeto"):
            (self.raiz / p).mkdir(parents=True)
        self.geral("- O build passa: `npm run build`\n- Sem segredo no código")

    def tearDown(self):
        self.tmp.cleanup()

    def geral(self, texto):
        (self.raiz / "docs/projeto/definicao-de-pronto.md").write_text(
            "# Definição de pronto\n\nÚltima atualização: 2026-12-13\n\n## Sempre\n" + texto, encoding="utf-8")

    def plano(self, criterios=CRITERIO, fora="- Edição em lote", pronto=CITA, status="em andamento"):
        texto = f"# X\n\nData: 2026-12-13 · Status: {status}\n\n## Requisitos\n- A\n"
        for nome, corpo in (("Fora de escopo", fora), ("Critérios de aceite", criterios),
                            ("Definição de pronto", pronto)):
            if corpo is not None:
                texto += f"\n## {nome}\n{corpo}\n"
        (self.raiz / "docs/memoria/planos/p.md").write_text(texto + "\n## Impacto\n- B\n", encoding="utf-8")

    def tarefas(self, texto):
        (self.raiz / "docs/memoria/passagens/p-tech-lead.md").write_text(
            "# P\n\n## Tarefas\n" + texto + "\n\n## Riscos\n- r\n", encoding="utf-8")

    def roda(self, prompt=None, papel="designer", cwd=None):
        if prompt is None:
            prompt = f"Você é o {papel} desta tarefa.\n\n- Plano: docs/memoria/planos/p.md\n"
            if papel.startswith("dev"):
                prompt += "- Passagem anterior: docs/memoria/passagens/p-tech-lead.md\n"
        entrada = {"tool_name": "Agent", "cwd": str(cwd or self.raiz), "tool_input": {"prompt": prompt}}
        r = subprocess.run([sys.executable, str(HOOK)], capture_output=True,
                           input=json.dumps(entrada, ensure_ascii=False).encode("utf-8"))
        self.assertEqual(r.returncode, 0, r.stderr.decode(errors="replace"))
        if not r.stdout.strip():
            return ""
        saida = json.loads(r.stdout)["hookSpecificOutput"]
        self.assertEqual(saida["permissionDecision"], "deny")
        return saida["permissionDecisionReason"]

    def passa(self, **k):
        self.assertEqual(self.roda(**k), "")

    def barra(self, trecho, **k):
        self.assertIn(trecho, self.roda(**k))

    def test_agente_fora_do_time_passa(self):
        self.passa(prompt="Procure onde a função X é usada")

    def test_plano_completo_passa(self):
        self.plano()
        self.passa()

    def test_secao_ausente(self):
        for campo, trecho in (("criterios", "Critérios de aceite"), ("fora", "Fora de escopo"),
                              ("pronto", "Definição de pronto")):
            with self.subTest(campo):
                self.plano(**{campo: None})
                self.barra(trecho)

    def test_secao_sem_conteudo_real(self):
        for texto in ("", "- ", "- a definir", "- <preencher>", "- <!-- nada -->", "- TBD"):
            for campo, trecho in (("criterios", "Critérios de aceite"), ("fora", "Fora de escopo"),
                                  ("pronto", "Definição de pronto")):
                with self.subTest(texto=texto, campo=campo):
                    self.plano(**{campo: texto})
                    self.barra(trecho)

    def test_fora_de_escopo_nenhum(self):
        self.plano(fora="- Nenhum")
        self.barra("precisa do motivo")
        self.plano(fora="- Nenhum: a mudança é só o texto do botão")
        self.passa()

    def test_criterio_vago(self):
        for texto in ("- O sistema deve funcionar corretamente", "- A tela é intuitiva", "- Validar o formulário"):
            with self.subTest(texto):
                self.plano(criterios=CRITERIO + "\n" + texto)
                self.barra("vago")

    def test_criterio_concreto_nao_e_barrado(self):
        for texto in ("- O botão da tela de login mostra \"Entrar\"",
                      "- Com 500 pedidos, a lista abre em menos de 2 segundos",
                      "- O cliente vê só os próprios pedidos",
                      "- Sem data, aparece um aviso",
                      "- Nada é gravado ao cancelar",
                      "- [ ] Ao cancelar, o status muda\n  para cancelado e o estoque volta"):
            with self.subTest(texto):
                self.plano(criterios=texto)
                self.passa()

    def test_definicao_geral(self):
        self.plano()
        self.geral("- <comando de build do projeto> passa")
        self.barra("por preencher")
        (self.raiz / "docs/projeto/definicao-de-pronto.md").unlink()
        self.barra("não existe")

    def test_modelos_das_skills(self):
        skills = HOOK.parent.parent / "skills"
        registro = (skills / "analista-requisitos/references/registro.md").read_text(encoding="utf-8")
        blocos = [b.split("\n```")[0] for b in registro.split("```markdown\n")[1:]]
        modelo = next(b for b in blocos if "## Critérios de aceite" in b)
        geral = next(b for b in blocos if b.startswith("# Definição de pronto"))
        (self.raiz / "docs/memoria/planos/p.md").write_text(modelo, encoding="utf-8")
        motivo = self.roda()
        for trecho in ("Critérios de aceite", "Fora de escopo"):
            self.assertIn(trecho, motivo)
        self.plano()
        destino = self.raiz / "docs/projeto/definicao-de-pronto.md"
        destino.write_text(geral, encoding="utf-8")
        self.barra("por preencher")
        preenchido = geral.replace("<comando do projeto>", "npm run check")
        destino.write_text(preenchido, encoding="utf-8")
        self.barra("por preencher")  # a linha do validador de API também precisa ser preenchida ou tirada
        preenchido = re.sub(r"^- A especificação da API valida:.*\n", "", preenchido, flags=re.M)
        destino.write_text(preenchido, encoding="utf-8")
        self.passa()
        lead = (skills / "tech-lead/references/modelos.md").read_text(encoding="utf-8")
        tarefa = lead[lead.index("### B1 ·"):lead.index("## Testes esperados")]
        self.tarefas(tarefa)
        self.barra("Tarefa B1", papel="dev back")
        self.tarefas(tarefa.replace("<comando ou teste que comprova>", "`npm test` passa"))
        self.passa(papel="dev back")

    def test_plano_inexistente_ou_nao_citado(self):
        self.barra("não existe")
        self.barra("não cita o plano", prompt="Você é o dev back desta tarefa. Faça o endpoint.")

    def test_plano_concluido_e_so_referencia(self):
        self.plano(criterios=None, status="concluído")
        self.passa()

    def test_caminho_absoluto_windows_e_subpasta(self):
        self.plano(fora=None)
        self.barra("Fora de escopo", cwd=tempfile.gettempdir(),
                   prompt=f"- Plano: {self.raiz}\\docs\\memoria\\planos\\p.md")
        self.barra("Fora de escopo", cwd=self.raiz / "docs/projeto")

    def test_tarefas_do_tech_lead(self):
        self.plano()
        boa = "### B1 · Criar rota\n- Passos:\n  1. x\n- Pronto quando: `npm test` passa\n"
        self.tarefas(boa)
        self.passa(papel="dev back")
        self.tarefas(boa + "\n### B2 · Outra\n- Passos:\n  1. x\n")
        self.barra("Tarefa B2", papel="dev back")
        self.tarefas(boa + "\n### F1 · Tela\n- Pronto quando: <comando ou teste que comprova>\n")
        self.barra("Tarefa F1", papel="dev front")
        self.tarefas("### B1 · Rota\n- Pronto quando:\n  - `npm test` passa\n  - responde 409\n")
        self.passa(papel="dev back")
        self.tarefas("nada")
        self.barra("não tem tarefas", papel="dev back")

    # --- trava do revisor, arquivos em paralelo e log ---

    def revisor(self, status="aprovado", verificacoes="| `npm test` | 0 | passou (3,1 s) |"):
        corpo = f"# Passagem: revisor · p\n\nData: 2026-12-13 · Plano: docs/memoria/planos/p.md\nStatus: {status}\n"
        if verificacoes is not None:
            corpo += "\n## Verificações executadas\n\n| Comando | Código de saída | Resultado |\n|---|---|---|\n" + verificacoes + "\n"
        (self.raiz / "docs/memoria/passagens/p-revisor.md").write_text(corpo + "\n## Problemas\nnenhum\n", encoding="utf-8")

    def test_qa_so_depois_do_revisor_aprovar(self):
        self.plano()
        for papel in ("qa", "segurança"):
            with self.subTest(papel):
                self.barra("ainda não passou", papel=papel)
                self.revisor(status="reprovado")
                self.barra("ainda não aprovou", papel=papel)
                self.revisor(status="aprovado | reprovado | bloqueado")
                self.barra("ainda não aprovou", papel=papel)
                self.revisor(verificacoes=None)
                self.barra("evidência das verificações", papel=papel)
                self.revisor(verificacoes="| `npm test` | 1 | FALHOU |")
                self.barra("comando que falhou", papel=papel)
                self.revisor()
                self.passa(papel=papel)
                (self.raiz / "docs/memoria/passagens/p-revisor.md").unlink()

    def test_revisor_sem_comando_declara_o_motivo(self):
        self.plano()
        self.revisor(verificacoes="Nenhuma verificação automática: o projeto não tem testes.")
        self.passa(papel="qa")

    def test_revisor_fora_da_equipe_nao_trava_o_qa(self):
        (self.raiz / "docs/memoria/planos/p.md").write_text("", encoding="utf-8")
        self.plano()
        plano = self.raiz / "docs/memoria/planos/p.md"
        plano.write_text(plano.read_text(encoding="utf-8")
                         + "\n## Equipe\nFicaram de fora: revisor — mudança só de texto; designer — sem tela\n", encoding="utf-8")
        self.passa(papel="qa")

    def test_back_e_front_no_mesmo_arquivo(self):
        self.plano()
        base = "- Arquivos: {}\n- Pronto quando: `npm test` passa\n"
        self.tarefas("### B1 · Rota\n" + base.format("src/api/pedidos.ts — criar")
                     + "\n### F1 · Tela\n" + base.format("src/ui/Pedidos.tsx — criar"))
        self.passa(papel="dev back")
        self.tarefas("### B1 · Rota\n" + base.format("src/api/pedidos.ts — criar, src/index.ts — alterar")
                     + "\n### F1 · Tela\n" + base.format("src/ui/Pedidos.tsx — criar\n  - src/index.ts — alterar"))
        self.barra("mesmo arquivo: src/index.ts", papel="dev front")
        self.tarefas("### B1 · Rota\n" + base.format("src/shared — alterar")
                     + "\n### F1 · Tela\n" + base.format("src/shared/tipos.ts — criar"))
        self.barra("mesmo arquivo", papel="dev back")

    def test_paralelo_exige_arquivos_declarados(self):
        self.plano()
        self.tarefas("### B1 · Rota\n- Pronto quando: `npm test` passa\n"
                     "\n### F1 · Tela\n- Arquivos: src/ui/Pedidos.tsx — criar\n- Pronto quando: `npm test` passa\n")
        self.barra('Tarefa B1: com back e front em paralelo, falta o campo "Arquivos"', papel="dev back")

    def log(self):
        arq = self.raiz / "docs/memoria/registro-agentes.jsonl"
        return [json.loads(l) for l in arq.read_text(encoding="utf-8").splitlines()] if arq.is_file() else []

    def test_log_registra_o_que_o_hook_barrou(self):
        self.plano(criterios=None)
        self.barra("Critérios de aceite")
        (evento,) = self.log()
        self.assertEqual((evento["evento"], evento["papel"]), ("barrado", "designer"))
        self.assertIn("Critérios de aceite", evento["motivos"][0])
        self.assertEqual(evento["plano"], "docs/memoria/planos/p.md")

    def test_log_registra_o_agente_que_terminou(self):
        self.plano()
        entrada = {"tool_name": "Agent", "cwd": str(self.raiz), "session_id": "abcdef123456",
                   "tool_input": {"prompt": "Você é o revisor desta tarefa.\n- Plano: docs/memoria/planos/p.md",
                                  "subagent_type": "time-de-agentes:revisor", "description": "Revisar entrega"},
                   "tool_response": {"content": [{"type": "text", "text": "APROVADO. Nada impede.\nsegredo: sk-NAO-LOGAR"}]}}
        r = subprocess.run([sys.executable, str(HOOK.with_name("registra_agente.py"))],
                           capture_output=True, input=json.dumps(entrada).encode("utf-8"))
        self.assertEqual(r.returncode, 0, r.stderr.decode(errors="replace"))
        (evento,) = self.log()
        self.assertEqual((evento["evento"], evento["veredito"], evento["agente"], evento["sessao"]),
                         ("executado", "APROVADO", "time-de-agentes:revisor", "abcdef12"))
        self.assertNotIn("sk-NAO-LOGAR", json.dumps(evento))

    def test_log_ignora_agente_fora_do_time_e_pode_ser_desligado(self):
        self.passa(prompt="Procure onde a função X é usada")
        self.assertEqual(self.log(), [])
        self.plano(criterios=None)
        import os
        os.environ["TIME_DE_AGENTES_LOG"] = "0"
        try:
            self.barra("Critérios de aceite")
        finally:
            del os.environ["TIME_DE_AGENTES_LOG"]
        self.assertEqual(self.log(), [])


if __name__ == "__main__":
    unittest.main()
