# Seção 12 — Evolução / Refatoração — ClassGraph 4.8.196

> **Status:** esqueleto do relatório (2026-12-07). O baseline “antes” está
> completo em [`antes/README.md`](antes/README.md). As seções marcadas com
> `[PREENCHER]` dependem da Parte A (`feat/refactorings`) e da medição “depois”.
> O Metrics produção-only ainda está pendente; não usar o XML de escopo amplo
> como valor final.

## 1. Contexto e objetivo

- Projeto: ClassGraph **4.8.196**, commit base **`8f16afe2`** (tag
  `classgraph-4.8.196`).
- Objetivo: refatorar um problema de manutenibilidade já diagnosticado na
  Seção 10, com pelo menos 5 refactorings do catálogo de Fowler e cerca de 100
  LOC de mudança.
- Alvo principal:
  `nonapi.io.github.classgraph.classpath.ClasspathOrder.addClasspathEntry(Object, ClassLoader, ScanSpec, LogNode)`,
  em `src/main/java/nonapi/io/github/classgraph/classpath/ClasspathOrder.java:377-606`.
- Alvo complementar opcional:
  `io.github.classgraph.AnnotationInfoList.handleRepeatableAnnotations`
  (`AnnotationInfoList.java:199`), se o churn/número de refactorings ficar
  abaixo do alvo.

### 1.1 Mapa smell → refactoring

| Smell / sintoma | Fonte | Refactoring Fowler |
|---|---|---|
| Long Method / Complex Method | Checkstyle (`MethodLength` 229, `CyclomaticComplexity` 72, `NPathComplexity` 817.240.320), CK (WMC 72, LOC 189) | Extract Method |
| Condicionais aninhadas | Checkstyle `NestedIfDepth` 4 (linha 530), CK aninhamento 6 | Replace Nested Conditional with Guard Clauses |
| `CollapsibleIfStatements` | PMD (450–452) | Consolidate Conditional Expression / Decompose Conditional |
| `EmptyCatchBlock` | PMD (427–429, 443–445, 588–590) | decisão separada; preservar comportamento/log |
| `NP_LOAD_OF_KNOWN_NULL_VALUE` | SpotBugs (487) | simplificação de guard clause / Replace Temp with Query |
| Blocos/logs repetidos | inspeção do método | Consolidate Duplicate Conditional Fragments |
| Variáveis temporárias | inspeção do método | Replace Temp with Query / Introduce Explaining Variable |

## 2. Baseline “antes”

Baseline medido em **2026-12-07** no `8f16afe2`, com `src/` e `pom.xml`
idênticos ao base. Artefatos brutos, summaries e checksums em
[`antes/`](antes/README.md).

| Ferramenta | Escopo | Resultado “antes” |
|---|---|---|
| Compilação | `src/main/java` | BUILD SUCCESS; 141 arquivos; `release 8` |
| Testes | suíte completa | **776 testes, 0 falhas, 0 erros, 7 skips** |
| Testes direcionados | 4 classes do alvo | **15 testes, 0 falhas, 0 erros, 3 skips** |
| Checkstyle 14.3.0 | `src/main/java` | **418 warnings, 0 erros**; 93 arquivos com avisos |
| PMD 7.17.0 | `src/main/java` | **185 achados**; 4 no alvo |
| SpotBugs 4.10.5 | `src/main/java` | **373 achados**; 5 no alvo |
| CK 0.7.0 | `ClasspathOrder` | WMC 134; LOC 379; LCOM* 0,7912; aninhamento 6 |
| CK 0.7.0 | `addClasspathEntry` | WMC 72; LOC 189; 4 parâmetros; aninhamento 6 |
| cloc 2.12 | `src/main/java` | 141 arquivos; 27.402 linhas de código |
| Metrics | escopo amplo | auxiliar; rerun produção-only pendente |

## 12.1 Refatorações realizadas

> Uma subseção por modificação. Cada uma deve registrar o problema, o
> refactoring, o diff (commit ou `git show`) e o resultado (testes/métricas).
> Preencher na `feat/refactorings`; não commitar este relatório na branch de
> código.

### 12.1.1 Extrair `toClasspathElementURL` (Extract Method)

- **Problema:** parsing de URL/URI/File/Path e fallbacks concentrado no método
  principal (região 416–455 no base).
- **Refactoring:** Extract Method.
- **Diff:** `[PREENCHER: commit / git show]`
- **Resultado:** `[PREENCHER: testes direcionados; efeito no método]`

### 12.1.2 Extrair `passesFilters` e consolidar condições (Extract Method + Consolidate Conditional Expression)

- **Problema:** filtros repetidos (`filter(...)` em 458, 487–488, 559–560) e
  `CollapsibleIfStatements` em 450–452.
- **Refactoring:** Extract Method + Consolidate Conditional Expression.
- **Diff:** `[PREENCHER: commit / git show]`
- **Resultado:** `[PREENCHER: PMD CollapsibleIfStatements; testes]`

### 12.1.3 Extrair o ramo URL-like com guard clauses (Extract Method + Guard Clauses)

- **Problema:** ramo URL-like (456–480) aninhado no método principal.
- **Refactoring:** Extract Method + Replace Nested Conditional with Guard Clauses.
- **Diff:** `[PREENCHER: commit / git show]`
- **Resultado:** `[PREENCHER: testes; complexidade do método principal]`

### 12.1.4 Extrair o ramo wildcard com guard clauses (Extract Method + Guard Clauses)

- **Problema:** ramo wildcard (481–547) com `NestedIfDepth` 4 na linha 530.
- **Refactoring:** Extract Method + Replace Nested Conditional with Guard Clauses.
- **Diff:** `[PREENCHER: commit / git show]`
- **Resultado:** `[PREENCHER: Checkstyle NestedIfDepth; testes]`

### 12.1.5 Extrair o caminho padrão e trocar temporárias (Extract Method + Replace Temp with Query)

- **Problema:** caminho padrão (548–605) ainda concentra filtros, duplicatas e
  log; variáveis temporárias dificultam a leitura.
- **Refactoring:** Extract Method + Replace Temp with Query / Introduce
  Explaining Variable.
- **Diff:** `[PREENCHER: commit / git show]`
- **Resultado:** `[PREENCHER: Checkstyle do alvo; CK; testes]`

### 12.1.6 Alvo complementar (opcional, a decidir no CP1)

- **Problema:** `AnnotationInfoList.handleRepeatableAnnotations` tem WMC 17,
  LOC 44, aninhamento 10 e 5 parâmetros no CK.
- **Refactoring:** `[PREENCHER: Extract Method / Guard Clauses / Extract Class]`
- **Diff:** `[PREENCHER: commit / git show]`
- **Resultado:** `[PREENCHER: CK/Checkstyle; testes]`

## 12.1.x Análise das métricas pós-refatoração

Escopo: produção (`src/main/java`), mesmo JDK/versões/opções do “antes”.
Metrics com rerun produção-only pendente; os demais valores vêm do baseline.

| Nível | Métrica | Antes (4.8.196) | Depois | Δ | Leitura |
|---|---|---|---|---|---|
| Projeto | TLOC / NCSS | 27.402 (cloc) / PENDENTE (NCSS) | [PREENCHER] | | |
| Projeto | NOC / NOI / ciclos | PENDENTE (Metrics) | [PREENCHER] | | |
| Pacote | CA / CE | PENDENTE (Metrics) | [PREENCHER] | | |
| Pacote | RMI / RMA / RMD | PENDENTE (Metrics) | [PREENCHER] | | |
| Classe | WMC / NOM / LCOM / NOF | 134 / 13 / 0,7912 / 7 (CK) | [PREENCHER] | | |
| Classe | DIT / NSC | 1 / PENDENTE (NSC via Metrics) | [PREENCHER] | | |
| Método | VG / NBD / PAR / MLOC | 72 (Checkstyle) / PENDENTE / 4 (CK) / 189 (CK) | [PREENCHER] | | |
| Alvo | WMC, LOC e aninhamento (CK) | 72 / 189 / 6 | [PREENCHER] | | |
| Alvo | Ciclomática / NPath / linhas (Checkstyle) | 72 / 817.240.320 / 229 | [PREENCHER] | | |
| Alvo | PMD `EmptyCatchBlock` / `CollapsibleIfStatements` | 3 / 1 | [PREENCHER] | | |
| Alvo | SpotBugs `NP_LOAD_OF_KNOWN_NULL_VALUE` | 1 | [PREENCHER] | | |

### Análise crítica

`[PREENCHER: quais métricas melhoraram, quais pioraram e quais ficaram estáveis;
explicar redistribuição de WMC, insensibilidade de métricas de pacote, custo de
extração de métodos e impacto nos smells.]`

## 12.2 Ferramentas, comandos e relatórios

### Versões

| Ferramenta | Versão / forma de uso |
|---|---|
| Checkstyle | 14.3.0 via `maven-checkstyle-plugin` 3.6.0 (JDK 21) |
| PMD / CPD | 7.17.0 via `maven-pmd-plugin` 3.28.0 |
| SpotBugs | 4.10.5 via `spotbugs-maven-plugin` 4.10.5.0 (`effort=Max`, `threshold=Low`) |
| CK | 0.7.0 |
| cloc | 2.12 (baseline histórico usava 2.11) |
| Maven | 3.9.16 (wrapper do projeto) |
| JDK de build/testes | 17 (Temurin 17.0.21.1) |

### Comandos

```bash
export JAVA_HOME=/tmp/opencode/jdk17
export PATH="$JAVA_HOME/bin:$PATH"

./mvnw -B -DskipTests compile
./mvnw -B test
./mvnw -B -Dtest=ClasspathOrderTest,ClasspathFinderTest,ClassLoaderFinderOrderTest,ClasspathOrderEquinoxSystemBundlesTest test
```

- Pipeline completo:
  `bash quality-reports/section12/comandos-secao12.sh --repo <repo> --out <dir> --label "<rótulo>"`.
  Ele roda CK, cloc, Checkstyle, PMD/CPD, SpotBugs, testes e chama
  `scripts/resumo_ferramentas.py` para gerar `achados.csv`/`resumo.txt`.
  Use `--out` diferente de `section12/antes`; o script bloqueia sobrescrever o
  baseline.
- Comandos e logs do baseline: [`antes/README.md`](antes/README.md).
- Checkstyle exige JDK 21; o runner/configuração está em
  `scripts/checkstyle/`.
- O “depois” deve usar o mesmo escopo, opções e exclusões do “antes”. Checklist e
  estrutura em [`depois/README.md`](depois/README.md); preencher após a
  integração da Parte A.

### Relatórios e diffs

- Baseline bruto: [`antes/`](antes/README.md).
- Checkstyle do alvo: [`antes/checkstyle/resumo.txt`](antes/checkstyle/resumo.txt).
- PMD do alvo: [`antes/pmd/resumo.txt`](antes/pmd/resumo.txt).
- SpotBugs do alvo: [`antes/spotbugs/resumo.txt`](antes/spotbugs/resumo.txt).
- CK do alvo: [`antes/ck/resumo.txt`](antes/ck/resumo.txt).
- Comportamento: [`antes/comportamento/resumo.txt`](antes/comportamento/resumo.txt).
- Metrics (auxiliar/pendente): [`antes/metrics/LEIA-ME.md`](antes/metrics/LEIA-ME.md).
- Diffs por commit: `[PREENCHER: git show <commit>]`.
- Diff final: `[PREENCHER: git diff 8f16afe2..HEAD]`.
- Churn: `[PREENCHER: git diff --stat / --numstat]`.

## 3. Critérios de aceite

- [ ] Pelo menos 5 refactorings diferentes do catálogo de Fowler.
- [ ] Churn em torno de 100 LOC, com delta líquido reportado.
- [ ] Motivação explícita por smell/ferramenta.
- [ ] Métricas antes/depois no mesmo escopo e configuração, com análise crítica.
- [ ] Suíte passando ou com as mesmas falhas do baseline (baseline: 776/0/0/7).
- [ ] Relatório com problema, solução e diff para cada modificação.
- [ ] Metrics produção-only do “antes” e do “depois” (pendente externo).
- [ ] PR apenas se o grupo decidir.

## 4. Limitações e riscos

- O Metrics de escopo amplo inclui testes/dependências e não serve como “antes”.
- cloc 2.12 substitui o 2.11 do baseline histórico; os totais batem com TLOC
  27.402.
- Métricas de pacote podem ficar estáveis; é esperado em refactoring local.
- Extração de método tende a aumentar o churn e reduzir pouco o delta líquido.
- Testes de path/UNC podem variar por SO; registrar diferenças.
- Logs são comportamento observável; preservar mensagens literalmente.
