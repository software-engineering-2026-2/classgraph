# Handoff — Seção 12, Parte A — Maria Luisa

> **Leia antes de qualquer comando.** Este documento é a passagem da Parte A da
> Seção 12. O baseline “antes” já está pronto (CP0). O código da refatoração vai
> **somente** na branch `feat/refactorings`; relatórios e medições ficam na
> `docs/quality-reports`. A `main` é imutável em `8f16afe2` (4.8.196).

Criado em 2026-12-07. Complementa `HANDOFF.md` (contexto geral) e
`HANDOFF-PARTE-B.md` (baseline, métricas e relatório).

## 0. Divisão e regras de branch

| Branch | Papel | Pode conter |
|---|---|---|
| `docs/quality-reports` | Handoffs, relatórios, medições e scripts | `quality-reports/**` |
| `feat/refactorings` | Código da Seção 12 | `src/main/java/**`, testes e, se indispensável, `pom.xml` |
| `main` | Base imutável (`8f16afe2`, 4.8.196) | Apenas o release original |

- **Parte A (você):** refatorar `ClasspathOrder.addClasspathEntry`.
- **Parte B (Rafael):** baseline antes/depois, métricas, tabela, relatório e o
  alvo complementar opcional `AnnotationInfoList.handleRepeatableAnnotations`.
- Código nunca vai para `docs/quality-reports`; handoff/medição nunca vai para
  `feat/refactorings`.
- Não commitar em `main`; não fazer force-push; preservar literalmente as
  mensagens de log (são comportamento observável).
- Antes de editar, rode `git branch --show-current`. Se não estiver em
  `feat/refactorings`, pare e troque.

## 1. CP0 — baseline “antes” está pronto

Baseline medido em **2026-12-07** no commit **`8f16afe2`** (tag
`classgraph-4.8.196`), com `src/` e `pom.xml` idênticos ao base. Artefatos em
`quality-reports/section12/antes/`; índice completo em
[`antes/README.md`](antes/README.md).

| Item | Resultado “antes” |
|---|---|
| Compilação | BUILD SUCCESS; 141 arquivos; `release 8` |
| Suíte completa | **776 testes, 0 falhas, 0 erros, 7 skips**; BUILD SUCCESS |
| Testes direcionados ao alvo | **15 testes, 0 falhas, 0 erros, 3 skips**; BUILD SUCCESS |
| Checkstyle | **418 warnings, 0 erros**; 141 arquivos, 93 com avisos |
| PMD | **185 achados**; 4 no alvo |
| SpotBugs | **373 achados**; 5 no alvo |
| CK `ClasspathOrder` | WMC **134**, LOC **379**, LCOM* **0,7912**, aninhamento **6** |
| CK `addClasspathEntry` | linha 378; WMC **72**, LOC **189**, 4 parâmetros, aninhamento **6** |
| cloc | 141 arquivos; **27.402** linhas de código |
| Metrics | produção-only (2026-12-13): `addClasspathEntry` VG **59**, NBD **7**, MLOC **211**; `ClasspathOrder` WMC **115** — ver [`antes/metrics/resumo.txt`](antes/metrics/resumo.txt) |

Critério de comportamento: o “depois” deve manter **0 failures e 0 errors**.
Qualquer falha nova é regressão. Os 7 skips da suíte completa são o baseline
esperado de skips (ambiente/plataforma).

## 2. Alvo e o que motivou a escolha

Arquivo: `src/main/java/nonapi/io/github/classgraph/classpath/ClasspathOrder.java`.
Método: `public boolean addClasspathEntry(Object pathElement, ClassLoader classLoader, ScanSpec scanSpec, LogNode log)`,
linhas **377–606** (230 linhas físicas).

| Fonte | Achado no alvo | Onde |
|---|---|---|
| Checkstyle | `CyclomaticComplexity` **72**, `NPathComplexity` **817.240.320**, `MethodLength` **229**, `ExecutableStatementCount` **87**, `JavaNCSS` **121** | linha 377 |
| Checkstyle | `NestedIfDepth` **4** | linha 530 (ramo wildcard) |
| Checkstyle | `LineLength` **117** | linha 385 |
| PMD | 3 `EmptyCatchBlock` | 427–429, 443–445, 588–590 |
| PMD | 1 `CollapsibleIfStatements` | 450–452 |
| SpotBugs | `NP_LOAD_OF_KNOWN_NULL_VALUE` | linha 487 |
| SpotBugs | `EI_EXPOSE_REP` (181, 190), `RV_RETURN_VALUE_IGNORED_INFERRED` (451), `REC_CATCH_EXCEPTION` (588) | no arquivo/alvo |
| CK | WMC 72; LOC 189; 4 parâmetros; aninhamento 6; 23 comparações; 6 try/catch | método, linha 378 |

Estrutura aproximada do método no base (use como referência, os números mudam
depois das extrações):

- 416–455: parsing de URL/URI/File/Path e fallbacks;
- 456–480: ramo URL-like;
- 481–547: ramo wildcard;
- 548–605: caminho padrão, filtros, duplicatas e log.

Mapa smell → refactoring sugerido:

| Smell | Refactoring Fowler | Efeito |
|---|---|---|
| Long Method / Complex Method (Checkstyle/CK) | **Extract Method** | quebra o método em orquestrador + auxiliares |
| `if` aninhados (Checkstyle `NestedIfDepth`, NPath) | **Replace Nested Conditional with Guard Clauses** | achata o fluxo e reduz NPath |
| Condições compostas / `CollapsibleIfStatements` (450–452) | **Consolidate Conditional Expression** / **Decompose Conditional** | remove o if colapsável e nomeia o filtro |
| `EmptyCatchBlock` (427–429, 443–445, 588–590) | decisão separada (ver §6) | se mexer, preserve o comportamento/log |
| `NP_LOAD_OF_KNOWN_NULL_VALUE` (487) | simplificação de guard clause / **Replace Temp with Query** | elimina fluxo de null confuso |
| Repetição de logs e blocos | **Consolidate Duplicate Conditional Fragments** | reduz duplicação e prepara extração |
| Variáveis temporárias | **Replace Temp with Query** / **Introduce Explaining Variable** | torna o papel de cada variável explícito |

## 3. Plano de refatoração (uma commit por refactoring)

Comece do `8f16afe2` na `feat/refactorings`. A sugestão é uma commitável por
vez; compile e rode os testes direcionados a cada commit. Não é obrigatório
seguir os nomes, mas mantenha um refactoring distinto por commit.

1. **Commit 1 — Extract Method:** extrair `toClasspathElementURL(...)` para o
   parsing e os fallbacks de URL/URI/File/Path (região 416–455). O método
   principal deve começar a virar orquestrador.
2. **Commit 2 — Extract Method + Consolidate Conditional Expression:** extrair
   `passesFilters(...)` e consolidar as condições de filtro; eliminar o
   `CollapsibleIfStatements` (450–452) e centralizar os dois `filter(...)`
   seguidos (458, 487–488, 559–560).
3. **Commit 3 — Extract Method + Guard Clauses:** extrair o ramo URL-like
   (`addUrlLikeClasspathEntry`) com guard clauses, sem `else` após `return`.
4. **Commit 4 — Extract Method + Guard Clauses:** extrair o ramo wildcard
   (`addWildcardedDirEntries`); é onde está o `NestedIfDepth` 4 (linha 530).
5. **Commit 5 — Extract Method + Replace Temp with Query:** extrair o caminho
   padrão (`addStandardClasspathEntry`), trocar temps por queries/variáveis
   explicativas e confirmar que o `CollapsibleIfStatements` (450–452) sumiu.
6. **Commit 6 (opcional, coordenar com B):** `Extract Class` de um helper de
   path/log, ou o alvo complementar `AnnotationInfoList.handleRepeatableAnnotations`.
   **Não** mexa no `AnnotationInfoList` sem combinar com B, que é o dono desse
   alvo opcional.

Depois de cada commit:

```bash
export JAVA_HOME=/tmp/opencode/jdk17
export PATH="$JAVA_HOME/bin:$PATH"
./mvnw -B -DskipTests compile
./mvnw -B -Dtest=ClasspathOrderTest,ClasspathFinderTest,ClassLoaderFinderOrderTest,ClasspathOrderEquinoxSystemBundlesTest test
```

O projeto compila com `-Xlint:all -Werror` e `release=8`: não introduza `var`,
APIs novas, warnings novos ou dependências novas. Siga o estilo existente; não
há formatter nesta versão.

## 4. O que preservar

- Assinatura pública do método e comportamento observável.
- Mensagens de log **literalmente** (inclusive “Found classpath element”,
  “Ignoring duplicate classpath element” etc.).
- Ordem de resolução de classpath, filtros, wildcard, duplicatas e fallbacks.
- Testes existentes; não “consertar” teste para acomodar mudança de comportamento.
- Casos de URL/URI/File/Path, wildcard, `*`, diretórios e JARs. Se alterar algum
  caminho delicado, adicione um teste de caracterização no mesmo commit.

## 5. Definição de pronto da Parte A

- Pelo menos **5 refactorings diferentes** do catálogo do Fowler (o plano tem 6).
- Churn em torno de **~100 LOC**; medir com `git diff --stat 8f16afe2..HEAD` e
  `git diff --numstat` e reportar o delta líquido (extração tende a dar churn
  alto e delta baixo; isso é esperado).
- Suíte completa passando com o mesmo baseline: **776/0/0/7**; testes
  direcionados: **15/0/0/3**.
- Sem warnings novos de compilação (`-Werror`).
- Commits pequenos, cada um compilando e passando os testes direcionados.
- Entregar ao B, no CP1: `git log --oneline 8f16afe2..HEAD`,
  `git diff --stat 8f16afe2..HEAD`, resultado dos testes e uma nota curta por
  commit (problema → refactoring → resultado).
- Não rodar as métricas oficiais do “depois”; o B faz isso no branch integrado,
  com o mesmo escopo. Se quiser uma checagem local, use logs em `/tmp` e não
  commite medições na `feat/refactorings`.

## 6. Decisões em aberto (não bloqueiam o começo)

- **3 `EmptyCatchBlock`:** o alvo principal é complexidade; não é obrigatório
  eliminar os três para fechar a Parte A. Se mexer, preserve a saída de log e
  combine com B. O catch da linha 588 também é `REC_CATCH_EXCEPTION` no
  SpotBugs; um tratamento intencional (comentário ou log) pode resolver os dois.
- **`NP_LOAD_OF_KNOWN_NULL_VALUE` (487):** pode desaparecer naturalmente com a
  simplificação dos filtros/guard clauses. Não force uma mudança de semântica
  só para zerar o aviso.
- **Testes de caracterização:** recomendados se você alterar wildcard,
  duplicatas ou formas URL/URI/File/Path. Caso contrário, a suíte existente cobre
  o básico.
- **PR:** destino (fork do curso ou upstream) é decisão do grupo; não abra PR
  sem confirmação.
- **Alvo complementar:** B decide no CP1 se `AnnotationInfoList` entra; não
  comece por ele.

## 7. Checkpoints

| Checkpoint | Quem | O que acontece |
|---|---|---|
| **CP0** | B | Baseline pronto (este documento + `antes/`). A valida o ambiente e começa. |
| **CP1** | A → B | Após o commit 5, A envia churn/testes/commits; B decide o alvo complementar. |
| **CP2** | A + B | Integração na `feat/refactorings`; B roda a suíte completa. |
| **CP3** | B | B mede o “depois” no branch integrado, fecha tabela/relatório; A revisa os diffs. |

## 8. Comandos rápidos

```bash
# Contexto
git fetch origin
git branch --show-current

# Se a branch existir:
git switch feat/refactorings
# Se ainda não existir:
git switch -c feat/refactorings 8f16afe2

# Confirmar que o código está no base (deve sair vazio):
git diff 8f16afe2 -- src pom.xml
git status --short

# Ambiente
export JAVA_HOME=/tmp/opencode/jdk17
export PATH="$JAVA_HOME/bin:$PATH"
./mvnw -v

# Baseline local antes de editar
./mvnw -B -DskipTests compile
./mvnw -B -Dtest=ClasspathOrderTest,ClasspathFinderTest,ClassLoaderFinderOrderTest,ClasspathOrderEquinoxSystemBundlesTest test

# Suíte completa no fim
./mvnw -B test

# Churn / commits
git log --oneline 8f16afe2..HEAD
git diff --stat 8f16afe2..HEAD
git diff --numstat 8f16afe2..HEAD
```

**Checkstyle:** a ferramenta 14.3.0 exige **JDK 21**; não rode com o JDK 17 do
build. O runner adaptado e a configuração estão em
`quality-reports/section12/scripts/checkstyle/` (na branch de docs), e o log da
execução do baseline está em `antes/checkstyle/checkstyle.log`. Se for rodar
localmente sobre o código refatorado, use `-Dclassgraph.src=<worktree-code>/src/main/java`
e `-Dout.dir=/tmp/...` para não sobrescrever o baseline. O B fará a medição
oficial do “depois”.

## 9. Referências

- Contexto geral: [`HANDOFF.md`](HANDOFF.md).
- Baseline e índice: [`antes/README.md`](antes/README.md).
- Checkstyle do alvo: [`antes/checkstyle/resumo.txt`](antes/checkstyle/resumo.txt).
- PMD do alvo: [`antes/pmd/resumo.txt`](antes/pmd/resumo.txt).
- SpotBugs do alvo: [`antes/spotbugs/resumo.txt`](antes/spotbugs/resumo.txt).
- CK do alvo: [`antes/ck/resumo.txt`](antes/ck/resumo.txt).
- Comportamento: [`antes/comportamento/resumo.txt`](antes/comportamento/resumo.txt).
- Metrics (produção-only e auxiliar): [`antes/metrics/LEIA-ME.md`](antes/metrics/LEIA-ME.md).
- Fork do curso: `https://github.com/software-engineering-2026-2/classgraph`.
