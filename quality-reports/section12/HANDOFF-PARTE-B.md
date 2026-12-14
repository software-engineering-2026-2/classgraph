# Handoff — Seção 12, Parte B (outra máquina)

> **Para o próximo usuário ou agente:** leia a seção 0 antes de qualquer comando. Este documento é a fonte de contexto da Parte B da Seção 12 e deve ser lido a partir da branch `docs/quality-reports`.

Criado em 2026-12-06. Complementa `HANDOFF.md` (contexto geral da Seção 12).

> **Status 2026-12-10:** baseline e medição “depois” concluídos. Parte A integrada em `feat/refactorings` @ `f1a656c1`; suíte `781/0/0/7`; relatório preenchido em [`relatorio-secao12.md`](relatorio-secao12.md). O Metrics produção-only continua pendente (Kayamori/IDE); nenhum PR foi aberto e o destino/base do PR está em aberto. Ver [`antes/README.md`](antes/README.md), [`depois/README.md`](depois/README.md) e [`HANDOFF-PARTE-A.md`](HANDOFF-PARTE-A.md).

> **Status 2026-12-13:** os dois XMLs do Metrics produção-only chegaram e foram validados: [`antes/metrics/`](antes/metrics/LEIA-ME.md) (`8f16afe2`) e [`depois/metrics/`](depois/metrics/LEIA-ME.md) (`f1a656c1`). As tabelas do relatório e do `HANDOFF.md` estão preenchidas. O Metrics não tem mais pendências; a única decisão aberta é o PR.

## 0. Modelo de branches (leia antes de editar)

| Branch | Papel | Pode conter |
|---|---|---|
| `docs/quality-reports` | Handoffs, relatórios, medições e scripts de análise | `quality-reports/**` |
| `feat/refactorings` | Código da Seção 12 | `src/main/java/**`, testes e, se indispensável, `pom.xml` |
| `main` | Base imutável da entrega (`8f16afe2`, 4.8.196) | Apenas o release original |

Regras:

- Código **nunca** vai para `docs/quality-reports`.
- Handoff, relatório ou medição **nunca** vai para `feat/refactorings`.
- Não commitar em `main`.
- Antes de editar, rode `git branch --show-current`. Se estiver na branch errada, pare e troque.
- Se você é um agente: não faça push/merge sem confirmação humana, não misture os tipos de arquivo e preserve as mensagens de log do código.
- `origin` = fork do curso (`software-engineering-2026-2/classgraph`). O upstream original é `classgraph/classgraph`; não abra PR para o upstream sem decisão do grupo.

### Divisão da equipe

- **Parte A — Maria Luisa:** refatoração do alvo principal `ClasspathOrder.addClasspathEntry`.
- **Parte B — Rafael:** baseline antes/depois, métricas, tabela, relatório e refatoração complementar opcional (`AnnotationInfoList.handleRepeatableAnnotations`).

### Ordem de execução

Não é “A inteira antes de B” nem o contrário. A ordem correta é:

1. **B começa primeiro** com o baseline de comportamento e de métricas no `8f16afe2` (CP0), antes de qualquer alteração de código.
2. **A refatora o `ClasspathOrder`** na `feat/refactorings` enquanto B prepara o esqueleto do relatório.
3. No **CP1**, B mede o churn/refactorings de A e decide se o alvo complementar entra.
4. No **CP2**, as mudanças são integradas na `feat/refactorings` e a suíte completa é executada.
5. **B termina por último**, medindo o “depois” no branch integrado, fechando a tabela e o relatório.

Resumo: **B abre o trabalho (baseline) e B fecha (depois/relatório); A fica no meio.** O alvo complementar de B pode rodar em paralelo com A, porque mexe em outro arquivo.

## 1. Contexto e objetivo

- Repositório base: ClassGraph **4.8.196**, commit **`8f16afe2a8483bd8e5f020da31e9b870fb267f4c`** (`8f16afe2`, tag `classgraph-4.8.196`).
- Fork do curso: `https://github.com/software-engineering-2026-2/classgraph`.
- A Seção 12 refatora um problema de manutenibilidade já diagnosticado na Seção 10.
- A Parte B é responsável por:
  - baseline de comportamento e de métricas no `8f16afe2`;
  - medição “depois” no branch integrado;
  - tabela antes/depois e análise crítica;
  - relatório da Seção 12 (12.1.x e 12.2);
  - refatoração complementar **opcional** de `AnnotationInfoList.handleRepeatableAnnotations`.
- Fora do escopo: refatoração do `ClasspathOrder` (Parte A), SonarQube, cobertura de testes e o checkout 5.0.0-SNAPSHOT.

## 2. Como obter o contexto em outra máquina

```bash
git clone https://github.com/software-engineering-2026-2/classgraph.git
cd classgraph
git fetch origin

# Ler os handoffs
git switch -c docs/quality-reports --track origin/docs/quality-reports
# abrir quality-reports/section12/HANDOFF.md e este arquivo
```

Para o código:

```bash
git switch -c feat/refactorings --track origin/feat/refactorings
```

Recomendado manter as duas branches disponíveis ao mesmo tempo com `git worktree`:

```bash
git clone https://github.com/software-engineering-2026-2/classgraph.git classgraph
cd classgraph
git fetch origin
git worktree add ../classgraph-docs -b docs/quality-reports --track origin/docs/quality-reports
git worktree add ../classgraph-code -b feat/refactorings --track origin/feat/refactorings
```

Assim:

- `../classgraph-docs` → handoffs, relatórios e medições;
- `../classgraph-code` → código da Seção 12.

Se `git worktree` não funcionar, use dois clones separados. Nunca misture os arquivos das duas branches em um mesmo commit.

## 3. Requisitos de ambiente

| Item | Requisito |
|---|---|
| JDK | **8 a 20**, preferir **17** (Temurin/Zulu/OpenJDK). JDK 21+ falha no `maven-enforcer-plugin`. Baseline: Temurin 17.0.21.1 em `/tmp/opencode/jdk17`. Checkstyle 14.3.0 exige JDK 21 e é rodado à parte. |
| `JAVA_HOME` | Exportado e com `$JAVA_HOME/bin` no `PATH`. |
| Maven | **Maven Wrapper 3.9.16** já incluído (`./mvnw`); não precisa instalar Maven. |
| Rede | Acesso a Maven Central e GitHub para baixar wrapper, dependências e ferramentas. |
| Disco | ~2–3 GB livres (repositório, `~/.m2`, `target/`). |
| RAM | 4 GB ou mais para compilar e rodar a suíte. |
| Python | 3.12 (somente biblioteca padrão) para os scripts de resumo. |
| SO | Linux, macOS ou Windows. Em Windows, usar WSL/Git Bash para os comandos bash. |

Ferramentas e versões de referência:

| Ferramenta | Versão / forma de uso |
|---|---|
| Checkstyle | 14.3.0 via `maven-checkstyle-plugin` 3.6.0 (exige JDK 21) |
| PMD / CPD | 7.17.0 via `maven-pmd-plugin` 3.28.0 |
| SpotBugs | 4.10.5 via `spotbugs-maven-plugin` 4.10.5.0 (`effort=Max`, `threshold=Low`) |
| CK | 0.7.0 (`ck-0.7.0-jar-with-dependencies.jar`) |
| cloc | 2.12 (o histórico usava 2.11) |
| Maven | 3.9.16 (wrapper do projeto) |
| JDK de build | 17 |

Verificação inicial:

```bash
java -version
./mvnw -v
```

## 4. Build e testes

```bash
export JAVA_HOME=/caminho/para/jdk17
export PATH="$JAVA_HOME/bin:$PATH"

# Compilação
./mvnw -B -DskipTests compile

# Suíte completa (776 testes; 386 arquivos em src/test/java)
./mvnw -B test
```

Testes direcionados ao alvo principal:

```bash
./mvnw -B -Dtest=ClasspathOrderTest,ClasspathFinderTest,ClassLoaderFinderOrderTest,ClasspathOrderEquinoxSystemBundlesTest test
```

Observações:

- O projeto compila com `-Xlint:all -Werror` e `release=8`; qualquer warning novo quebra o build.
- Registre as falhas pré-existentes do baseline antes de qualquer alteração; o “depois” deve ter as mesmas falhas ou nenhuma.
- O hook `.github/pre-commit` é opcional e roda os testes; instale só se quiser: `ln -s ../../.github/pre-commit .git/hooks/pre-commit`.
- Não há `formatter-maven-plugin` nesta versão; siga o estilo dos arquivos existentes.

## 5. Escopo congelado do baseline

Manter o mesmo escopo, JDK, versões, opções e exclusões no “antes” e no “depois”:

- Método/classe alvo: `ClasspathOrder` e `nonapi.io.github.classgraph.classpath.ClasspathOrder.addClasspathEntry`.
- Contexto de pacote: `nonapi.io.github.classgraph.classpath` (7 arquivos).
- Métricas de projeto: `src/main/java`.
- Excluir `src/test/java` e código gerado.
- Não usar a tabela da Seção 10.1 (módulo 5.0) como “antes”; o “antes” é um novo baseline no 4.8.196.

## 6. Ferramentas, versões e comandos

Referências já existentes:

- `quality-reports/comandos.sh` — pipeline da Seção 10 (CK, cloc, SpotBugs, PMD/CPD).
- `quality-reports/README.md` — versões, escopo e limitações.
- `quality-reports/gerar-resumos.py` — gera CSVs e resumos a partir dos dados brutos.

O script atual grava em `quality-reports/{metrics,pmd,spotbugs}`. Para a Seção 12, o pipeline está em:

```text
quality-reports/section12/comandos-secao12.sh
quality-reports/section12/scripts/resumo_ferramentas.py
```

Contrato implementado:

```bash
bash quality-reports/section12/comandos-secao12.sh \
  --repo <worktree-ou-clone-com-src-e-pom> \
  --out  <worktree-docs>/quality-reports/section12/antes \
  --label "BASELINE 4.8.196"
```

- `--repo` aponta para o código a medir: no “antes”, a própria `docs/quality-reports` (código em `8f16afe2`); no “depois”, o worktree `feat/refactorings` integrado.
- `--out` aponta para `section12/antes` ou `section12/depois`; o script bloqueia sobrescrever `section12/antes`.
- O script roda CK, cloc, Checkstyle, PMD/CPD, SpotBugs e os testes; salva logs em `<out>/{comportamento,ck,cloc,checkstyle,pmd,spotbugs}` e chama `scripts/resumo_ferramentas.py` para gerar `achados.csv`/`resumo.txt`.
- O plugin Eclipse Metrics é externo (Kayamori); o script não o executa. Configuração produção-only do projeto Eclipse (só `src/main/java`, sem nature m2e, libs `narcissus` e `jdt.annotation`): ver [`depois/metrics/LEIA-ME.md`](depois/metrics/LEIA-ME.md). Usar a mesma no “antes”.
- Nunca inventar valores; ausências devem ser registradas como “não disponível”.

Todas as ferramentas, inclusive o Metrics produção-only, foram rodadas no baseline e no “depois”. Os dois XMLs do Metrics chegaram em 2026-12-13.

Se for preciso rerodar o Metrics:

1. Montar o projeto Eclipse como descrito em `depois/metrics/LEIA-ME.md` e exportar o XML.
2. Salvar como `section12/<antes|depois>/metrics/metrics-4.8.196-<data>-producao.xml` e registrar o SHA-256 no `SHA256SUMS` da pasta.
3. Validar: 141 fontes, `NOP=13`, `TLOC` igual ao cloc (27.402 antes; 27.433 depois) e nenhum pacote de teste.
4. Comparar os valores do plugin nos dois XMLs, sem misturar com valores recalculados.

## 7. Tarefas da Parte B (checklist)

- [x] **B0 — Contexto:** contexto lido; código base confirmado idêntico a `8f16afe2`; a `feat/refactorings` ainda será criada/confirmada pela Parte A.
- [x] **B1 — Baseline de comportamento:** `compile` + suíte completa no `8f16afe2`; resultados em `section12/antes/comportamento/` (776/0/0/7; direcionados 15/0/0/3).
- [x] **B2 — Baseline de métricas:** CK, cloc, Checkstyle, PMD/CPD e SpotBugs em `section12/antes/`; Metrics produção-only no `8f16afe2` recebido em 2026-12-13 (`antes/metrics/`).
- [x] **B3 — Esqueleto do relatório:** estrutura 12.1/12.1.x/12.2 preparada e preenchida.
- [x] **B4 — CP1:** churn/LOC/nº de refactorings medidos; alvo complementar não entrou (8 refactorings já atendem).
- [x] **B5 — Alvo complementar (opcional):** não aplicável; decisão de manter apenas a Parte A.
- [x] **B6 — Depois:** suíte completa e pipeline executados em `section12/depois/` no `f1a656c1`; Metrics produção-only recebido em 2026-12-13 (`depois/metrics/`).
- [x] **B7 — Tabela:** tabela e análise crítica preenchidas no relatório; 31/84 explicados.
- [x] **B8 — Relatório e diffs:** 12.1.x, 12.2, diffs por commit e diff final documentados; critérios revisados.

## 8. Pendências que dependem de Rafael / do grupo

| Item | Para quê | Status |
|---|---|---|
| Checkstyle bruto (XML/HTML/CSV) + configuração/versão da Seção 10.3 | Comparar o alvo e reproduzir os números | DISPONÍVEL em `section12/antes/checkstyle/` |
| Baseline do Metrics plugin no 4.8.196 | Comparação antes/depois no mesmo escopo | RECEBIDO e validado em `section12/antes/metrics/` (2026-12-13); o XML de escopo amplo fica como auxiliar |
| Metrics plugin “depois” (`f1a656c1`) | Comparação antes/depois no mesmo escopo | RECEBIDO e validado em `section12/depois/metrics/` (2026-12-13) |
| Confirmação do escopo do baseline | Garantir mesma configuração | CONFIRMADO: produção-only (`src/main/java`) |
| Testes de caracterização | Decidir se serão adicionados | ADICIONADOS em `135e532e` (5 testes) |
| Tratamento dos 3 `EmptyCatchBlock` | Decidir se entram ou ficam de fora | 2 removidos; 1 remanescente intencional (`addStandardClasspathEntry:467-469`) |
| Destino do PR | Fork do curso ou upstream | PENDENTE — nenhum PR aberto |

Se algo não chegar: regenerar com as ferramentas disponíveis, registrar a limitação e seguir. Não bloquear a entrega por um item opcional.

## 9. Coordenação com a Parte A (Maria Luisa)

- **CP0:** B entrega o baseline de comportamento e métricas; A só valida commits depois disso.
- **CP1:** após o commit 5 de A, B mede churn/LOC/refactorings e decide o alvo complementar.
- **CP2:** integrar A (+B, se houver) na `feat/refactorings`; rodar a suíte completa.
- **CP3:** B mede o “depois” no branch integrado, fecha a tabela/relatório; A revisa os diffs.

Regras:

- A Parte B não edita `ClasspathOrder`; a Parte A não edita `AnnotationInfoList`.
- Como os arquivos são distintos, o merge deve ser limpo. Se houver conflito, pare e alinhe com a outra pessoa.
- Preservar literalmente as mensagens de log; elas são comportamento observável.
- Só a Parte B mede o “depois” no branch integrado, para manter o escopo consistente.
- Não fazer force-push nem reescrever commits já publicados.

## 10. Limitações e riscos

- **JDK 21+** é bloqueado pelo enforcer; usar JDK 8–20 (preferir 17). O baseline usou JDK 17 em `/tmp/opencode/jdk17`; Checkstyle exige JDK 21.
- Sem `matplotlib`/`pandas`: não gerar figuras; os CSVs ficam prontos para uso externo.
- SonarQube está fora do escopo da Seção 12.
- Testes de path/UNC podem variar por SO; registrar diferenças.
- Rede instável ou rate limit do Maven Central pode exigir repetir downloads.
- Usar sempre 4.8.196; ignorar 5.0.0-SNAPSHOT e o módulo `classgraph-classpath`.
- Extração de método tende a dar churn alto e delta líquido baixo; medir antes de decidir o alvo complementar.
- Métricas de pacote podem ficar estáveis; isso é esperado em refactoring local.

## 11. Entregáveis e definição de pronto

- `quality-reports/section12/antes/` com comportamento e métricas brutas do `8f16afe2` — **pronto**, inclusive Metrics produção-only.
- `quality-reports/section12/depois/` com as mesmas métricas no branch integrado — **pronto**, inclusive Metrics produção-only.
- Pipeline reproduzível: `quality-reports/section12/comandos-secao12.sh` + `scripts/resumo_ferramentas.py`.
- Tabela §7 do `HANDOFF.md` preenchida, com análise crítica.
- Relatório da Seção 12 com 12.1 (uma subseção por modificação, com diff) e 12.2 (ferramentas e relatórios).
- Diffs por commit e diff final `8f16afe2..HEAD`.
- Suíte passando ou com as mesmas falhas do baseline.
- Critérios de aceite do `HANDOFF.md` §11 verificados.

## 12. Referências

- Contexto geral: `quality-reports/section12/HANDOFF.md`.
- Relatórios da Seção 10: `quality-reports/bad-smells/`, `quality-reports/pmd/`, `quality-reports/spotbugs/`, `quality-reports/metrics/`.
- Reprodução: `quality-reports/section12/comandos-secao12.sh`, `quality-reports/section12/scripts/`, `quality-reports/comandos.sh`, `quality-reports/README.md`.
- Fork do curso: `https://github.com/software-engineering-2026-2/classgraph`.
- Upstream: `https://github.com/classgraph/classgraph`.

## 13. TL;DR

```bash
# Contexto (docs)
git clone https://github.com/software-engineering-2026-2/classgraph.git classgraph
cd classgraph
git fetch origin
git worktree add ../classgraph-docs -b docs/quality-reports --track origin/docs/quality-reports
git worktree add ../classgraph-code -b feat/refactorings --track origin/feat/refactorings

# Ambiente
export JAVA_HOME=/caminho/para/jdk17
export PATH="$JAVA_HOME/bin:$PATH"

# Baseline (docs, código em 8f16afe2)
cd ../classgraph-docs
./mvnw -B -DskipTests compile
./mvnw -B test

# Depois (code, após integrar a Parte A)
cd ../classgraph-code
./mvnw -B -DskipTests compile
./mvnw -B test

# Pipeline completo (script fica no worktree de docs)
cd ../classgraph-docs
bash quality-reports/section12/comandos-secao12.sh \
  --repo ../classgraph-code \
  --out quality-reports/section12/depois \
  --label "DEPOIS"

# Relatórios: commitar apenas em docs/quality-reports
cd ../classgraph-docs
git add quality-reports/section12
git commit -m "docs: update section 12 metrics and report"
git push origin docs/quality-reports
```
