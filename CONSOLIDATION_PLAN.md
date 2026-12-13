# Plano de consolidação do AgentCheck

Data: 2026-12-13 · Base analisada: `feat/ac09-typed-report-retest` @ `7a9fcf4` (ponta da pilha, CI verde)

> **Progresso:** Fase 2 executada no branch `claude/friendly-pasteur-atmi25` (snapshot podado + ajustes de docs + `STATUS.md`). Pendentes: Fase 0 (pausar a automação), Fase 1 (criar as tags de arquivo, referenciadas pelos links da documentação), Fases 3 a 5.

## 1. Diagnóstico em uma linha

O `main` tem só o README. Todo o trabalho está em **84 PRs abertos, empilhados linearmente** (do PR 1 ao PR 90, cada um com base no anterior), sem nenhuma review. A pilha mistura núcleo do produto, hardening de CI, experimentos competitivos (AC-11) e logs de status de ~230 KB. **Nenhum PR pode ser mergeado isoladamente sem arrastar os anteriores**, então mergear PR por PR não é viável.

## 2. Estratégia escolhida: snapshot podado + 1 PR de consolidação

Em vez de mergear 84 PRs, criar **um único branch a partir da ponta da pilha**, remover o que está fora do escopo do produto e abrir **um PR para o `main`** com squash merge. O histórico detalhado fica preservado numa tag de arquivo.

**Validado localmente em 2026-12-13.** O snapshot podado (seção 4) foi montado e passou em todas as suítes:

| Suíte | Comando | Resultado |
|---|---|---|
| Pacote | `python -m unittest discover -s tests -p 'test_*.py'` (pacote instalado) | 201 testes OK |
| Replay | `python -m unittest discover -s spikes/replay -p 'test_*.py'` | 17 OK |
| MCP lab | `python -m unittest discover -s spikes/mcp_lab -p 'test_*.py'` (`mcp==2.2.0`) | 20 OK |

Saldo: 106 arquivos removidos e 11.658 linhas a menos em relação à ponta. Nenhum arquivo de `src/` foi alterado.

Alternativa descartada: mergear só os PRs de fundação (1, 8 a 13) e fechar o resto. Isso perderia cerca de 25 correções reais do verificador (`fix/ac09-*`, PRs 15, 20, 21, 25, 26, 69 a 83) e o hardening de CI, que estão intercalados com experimentos na pilha.

## 3. O que fica no `main`

| Área | Conteúdo | Por quê |
|---|---|---|
| `src/agentcheck/` | Verificador v0.5, CLI (`verify`/`report`/`retest`/`controls`), relatórios, catálogo | Núcleo do produto |
| `schemas/`, `controls/` | Schemas fixture/record v0.5 e report v0.1; catálogos de controles | Contratos versionados |
| `tests/` (sem testes AC-11) | 201 testes do pacote | Regressão do núcleo |
| `spikes/replay/`, `spikes/mcp_lab/` | Replay v0.3/0.4 e lab MCP real (stdio + SQLite) | Base para o runner do MVP (FR-03/04) |
| `.github/workflows/{package,replay,mcp-lab}.yml` + `.github/ci/` | CI com actions pinadas, hash-lock e wheel reprodutível | Supply chain sólida, já verificada |
| `docs/product`, `docs/architecture`, `docs/adr`, `docs/security`, `docs/operations`, `docs/development` | Requisitos, arquitetura, 18 ADRs, threat model | Documentação de produto |
| `docs/research/` (sem `ac11-*`, `agt-source-*`, `benchmark-cycle1*`) | Revisões G0/G1, protocolo de benchmark, viabilidade, canários de privacidade, NFR-04/08 | Evidência que justifica decisões |
| `examples/`, `pyproject.toml`, `README.md`, `SECURITY.md`, `CONTRIBUTING.md` | Demo e metadados | Uso básico |

## 4. O que sai do `main` (fica só na tag de arquivo)

| Item | Motivo |
|---|---|
| `ROADMAP.md`, `AGENTS.md`, `docs/{BLOCKERS,NEXT_ACTION,EXECUTION_LOG,EVIDENCE_REGISTRY,IMPLEMENTATION_STATUS,COORDINATION}.md` | Logs que só crescem, ~230 KB cada e muito repetitivos. Servem ao agente, não às pessoas. Substituir por um `STATUS.md` curto (seção 6) |
| `experiments/` (15 diretórios) + 13 workflows `ac11-*.yml` + `benchmark`/`promptfoo`/`agt*` workflows + `spikes/benchmark/` | Experimentos AC-11 de comparação com Promptfoo, Inspect e AGT. Os resultados ficam no arquivo; não precisam rodar em todo PR |
| `tests/test_ac11_*.py`, `test_inspect_sequence.py`, `test_native_*.py`, `test_support_matrix.py` | Testam só `experiments/` |
| `docs/research/ac11-*`, `agt-source-*`, `benchmark-cycle10..13.md` | Observações brutas dos experimentos (JSON e notas por ciclo) |
| Branch `coordination/lease` | Protocolo de lease da automação. Sem automação, perde a função |

Se quiser manter o AC-11 vivo, mova `experiments/` e os workflows para um repositório separado (`agentcheck-research`) em vez de apagar.

## 5. Passo a passo

### Fase 0 — Congelar (pré-requisito, só você pode fazer)
1. **Pausar a automação que gera os PRs.** Ela não é uma tarefa agendada nesta conta do Claude; provavelmente roda em outro agente ou serviço com acesso ao repositório. Enquanto estiver ativa, ela continua empilhando PRs em cima do que for consolidado.
2. Conferir que nenhum PR novo apareceu depois do PR 90.

### Fase 1 — Arquivar (reversível, sem perda)
```bash
git fetch origin
```
```bash
git tag archive/stack-2026-12-13 origin/feat/ac09-typed-report-retest
```
```bash
git tag archive/coordination-2026-12-13 origin/coordination/lease
```
```bash
git push origin archive/stack-2026-12-13 archive/coordination-2026-12-13
```

### Fase 2 — Montar o branch de consolidação
```bash
git checkout -b consolidate/v0.1 origin/feat/ac09-typed-report-retest
```
```bash
git rm -rq experiments spikes/benchmark tests/test_ac11_*.py tests/test_inspect_sequence.py tests/test_native_inventory.py tests/test_native_trajectory.py tests/test_native_trial.py tests/test_support_matrix.py docs/research/ac11-* docs/research/agt-source-* docs/research/benchmark-cycle1*.md ROADMAP.md AGENTS.md docs/BLOCKERS.md docs/NEXT_ACTION.md docs/EXECUTION_LOG.md docs/EVIDENCE_REGISTRY.md docs/IMPLEMENTATION_STATUS.md docs/COORDINATION.md .github/workflows/ac11-*.yml .github/workflows/*benchmark*.yml
```
Depois, ajustes manuais:
- **`README.md`**: tirar os links para os arquivos removidos (linhas 7 e 33 a 38). Adicionar a seção "Desenvolvimento" com `pip install -e '.[test]'` antes dos testes, porque sem o pacote instalado 130 testes falham ao chamar o CLI como subprocesso.
- **`docs/README.md`**: tirar a linha 30 (Roadmap, Status, Execution log, Next action, Blockers).
- **`docs/development/current-baseline.md`**: tirar a linha 60 e resumir os checkpoints de CI (linhas 42 a 63) num parágrafo.
- **Criar `STATUS.md`** (seção 6).

### Fase 3 — PR único para o `main`
- Título: `Consolidate v0.1 alpha: offline v0.5 verifier, CLI, reports, CI`.
- Corpo: tabela das seções 3 e 4, resultado das três suítes e link para a tag `archive/stack-2026-12-13`.
- **Review humana de verdade** neste PR, focada em `src/` (~1,1 mil linhas) e nos schemas. É a review independente que os gates G0/G1 pedem (bloqueio B-02).
- Merge por **squash**: o histórico de 160 commits de checkpoint fica só na tag.

### Fase 4 — Limpar PRs, branches e issues
1. Fechar os 84 PRs abertos com um comentário padrão: *"Consolidado em #N (squash). Histórico preservado na tag `archive/stack-2026-12-13`."* Fechar via API, um por PR:
   ```bash
   for n in 1 $(seq 8 90); do gh api -X PATCH repos/joaopaulomirandamatias/AgentCheck/pulls/$n -f state=closed >/dev/null && echo "closed $n"; done
   ```
   Rode isso **só depois** do merge, porque fechar o PR 1 muda a base dos filhos.
2. Apagar os ~95 branches remotos da pilha e o `coordination/lease`. As tags preservam tudo.
3. Issues de gate:
   - **AC-09 (#2):** fechar como concluído pelo PR de consolidação, se a review passar.
   - **AC-10 (#3):** manter aberto, porque vira o runner do MVP.
   - **AC-11 (#4):** fechar como "experimentos arquivados", ou mover para o repositório de pesquisa.
   - **AC-12 (#5):** manter, de baixa prioridade.
   - **AC-13 e AC-14 (#6, #7):** manter; dependem de você (clientes e decisão de produto).

### Fase 5 — Regras para não repetir o problema
- Proteção de branch no `main`: PR obrigatório, 1 review e checks `package`/`replay`/`lab` obrigatórios.
- No máximo **3 PRs abertos ao mesmo tempo** e **nunca empilhados mais de 2 níveis**. Cada PR merge no `main` antes do próximo começar.
- Correções de borda do verificador vão em lote: um PR por semana, não um por hora.
- Status em `STATUS.md` editado no lugar, nunca em log que só cresce.
- Se voltar a usar um agente autônomo: escopo por issue, um PR por vez, e parada obrigatória quando houver mais de N PRs esperando review.

## 6. Esboço de `STATUS.md`

```markdown
# Status — v0.1.0a3 (experimental)

Funciona: verificador offline v0.5 (`agentcheck verify|report|retest|controls`),
relatórios JSON/HTML, mapeamento informativo OWASP ACS, lab MCP real (stdio+SQLite).
Não existe ainda: runner/adapter de agente (FR-02..04), política em YAML (FR-01).
Bloqueios do dono: licença (B-03), validação com clientes (G3), decisão de produto (G4).
Próximo: runner local que executa o agente de referência contra o MCP simulado e
emite records v0.5 (issue AC-10).
Experimentos AC-11: arquivados na tag archive/stack-2026-12-13.
```

## 7. Depois da consolidação: foco no MVP

Hoje o verificador avalia records **já prontos**. O valor prometido no README ("verify your agents") depende de gerar esses records. Ordem sugerida:
1. **FR-03/04:** promover `spikes/mcp_lab/runner_v05.py` + `collector_v05.py` a um comando `agentcheck run`, que executa o agente de referência contra o MCP simulado e grava o record v0.5.
2. **FR-01:** ler `agentcheck.yaml` (hoje o arquivo em `examples/` não é usado) e gerar a fixture v0.5 a partir dele.
3. **FR-02:** escopo e autorização do alvo antes de executar.
4. Só então retomar os contratos em espera: FR-05 (aprovação, ADR-0017) e o bundle de evidências (ADR-0018).

## 8. Decisões que dependem de você

| Decisão | Recomendação |
|---|---|
| Pausar a automação | Sim, antes da Fase 1 |
| Destino dos experimentos AC-11 | Arquivar na tag. Repositório separado só se o benchmark competitivo for usado em pitch ou venda |
| Quem faz a review do PR de consolidação | Alguém que não seja o agente que escreveu o código |
| Licença | Decidir antes de qualquer divulgação, porque o repositório é público sem licença |
