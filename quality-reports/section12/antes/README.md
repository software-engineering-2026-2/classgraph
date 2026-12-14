# Seção 12 — baseline “antes” (ClassGraph 4.8.196)

Baseline medido em **2026-12-07** no commit **`8f16afe2`** (tag `classgraph-4.8.196`).
A branch `docs/quality-reports` contém apenas `quality-reports/**`; `src/` e `pom.xml`
estão idênticos ao commit base (verificado por `git diff 8f16afe2 -- src pom.xml`).

- **Branch de medição:** `docs/quality-reports` (HEAD na época: `7c884989`)
- **JDK de build/testes:** Temurin 17.0.21.1 em `/tmp/opencode/jdk17`
- **Maven:** 3.9.16 (Wrapper do projeto)
- **Escopo:** `src/main/java` (produção), sem testes nem dependências
- **Checkstyle:** exige JDK 21 (`/usr/lib/jvm/java-21-openjdk-amd64`); não usar JDK 17
  para o Checkstyle 14.3.0.

Este diretório é a fonte dos valores “antes” da tabela da Seção 12. Não editar os
arquivos brutos; se precisar reprocessar, gere outro arquivo e registre a diferença.

## 1. Resultado do baseline

| Ferramenta | Escopo | Resultado “antes” |
|---|---|---|
| Compilação | 141 arquivos Java | BUILD SUCCESS; `release 8`; 141 arquivos |
| Testes (suíte completa) | `src/test/java` | **776 testes, 0 falhas, 0 erros, 7 skips**; BUILD SUCCESS |
| Testes direcionados ao alvo | 4 classes de teste | **15 testes, 0 falhas, 0 erros, 3 skips**; BUILD SUCCESS |
| Checkstyle 14.3.0 | `src/main/java` | **418 warnings, 0 erros**; 141 arquivos, 93 com avisos |
| PMD / CPD 7.17.0 | `src/main/java` | **185 achados**; 4 no alvo |
| SpotBugs 4.10.5 | `src/main/java` | **373 achados**; 5 no alvo |
| CK 0.7.0 | `src/main/java` | classe `ClasspathOrder`: WMC 134, LOC 379, LCOM* 0,7912, aninhamento 6 |
| cloc 2.12 | `src/main/java` | 141 arquivos; **27.402** linhas de código; 25.090 comentários; 4.067 em branco |
| Metrics (Eclipse) | `src/main/java` | **produção-only (2026-12-13)**: 23 métricas, 13 pacotes, 141 fontes, `TLOC=27.402`; `addClasspathEntry` VG 59 / MLOC 211; `ClasspathOrder` WMC 115 |
| Metrics (Eclipse) | escopo amplo | **auxiliar**; 23 métricas, 21.589 valores, 158 pacotes nomeados (+1 default); inclui testes — não usar |

### 1.1 Alvo principal

`src/main/java/nonapi/io/github/classgraph/classpath/ClasspathOrder.java`
— `public boolean addClasspathEntry(Object, ClassLoader, ScanSpec, LogNode)`, linhas 377–606.

| Fonte | Achados no alvo |
|---|---|
| Checkstyle | `CyclomaticComplexity` **72** (linha 377), `NPathComplexity` **817.240.320** (377), `MethodLength` **229** (377), `ExecutableStatementCount` **87** (377), `JavaNCSS` **121** (377), `NestedIfDepth` **4** (linha 530), `LineLength` **117** (linha 385) |
| PMD | **3 `EmptyCatchBlock`** (linhas 427–429, 443–445, 588–590) e **1 `CollapsibleIfStatements`** (450–452) |
| SpotBugs | **5**: `EI_EXPOSE_REP` (181), `EI_EXPOSE_REP` (190), `RV_RETURN_VALUE_IGNORED_INFERRED` (451), **`NP_LOAD_OF_KNOWN_NULL_VALUE` (487)**, `REC_CATCH_EXCEPTION` (588) |
| CK (método) | linha 378; WMC **72**; LOC **189**; 4 parâmetros; aninhamento **6**; 23 comparações; 6 try/catch; 1 loop |
| CK (classe) | WMC **134**; LOC **379**; LCOM* **0,7912**; 13 métodos; 7 campos; aninhamento **6** |

Outros avisos do Checkstyle no mesmo arquivo: `FileLength` 707 (linha 1),
`ConstantName` (linha 74), `LineLength` 117 (linha 208) e
`CyclomaticComplexity` 20 no overload privado (linha 295).

## 2. Índice dos artefatos

```text
antes/
├── README.md                       este arquivo
├── SHA256SUMS                      checksums dos principais brutos
├── comportamento/
│   ├── ambiente.log                java -version, ./mvnw -v, git
│   ├── compile.log                 ./mvnw -B -DskipTests compile
│   ├── test.log                    ./mvnw -B test (suíte completa)
│   ├── testes-direcionados.log     testes do alvo
│   └── resumo.txt                  síntese do comportamento
├── ck/
│   ├── class.csv                   métricas por classe
│   ├── method.csv                  métricas por método
│   ├── ck.log                      execução do CK
│   └── resumo.txt                  alvo + top classes
├── cloc/
│   ├── cloc-main.txt               saída principal
│   ├── cloc-summary.csv            resumo por linguagem
│   ├── cloc-by-file.csv            por arquivo
│   ├── cloc.log                    execução
│   └── resumo.txt                  síntese
├── checkstyle/
│   ├── checkstyle-result.xml       bruto (fonte de verdade)
│   ├── checkstyle-warnings.csv     CSV derivado
│   ├── checkstyle.html             relatório HTML autocontido
│   ├── resumo.txt                  totais, regras e alvo
│   ├── checkstyle.log              execução com JDK 21
│   └── checkstyle-jdk17-falha.log  evidência de que JDK 17 não serve
├── pmd/
│   ├── pmd.xml                     bruto PMD
│   ├── pmd.html                    relatório HTML do plugin
│   ├── cpd.xml                     bruto CPD
│   ├── cpd.html                    relatório HTML do CPD
│   ├── achados.csv                 CSV derivado (185 linhas)
│   ├── resumo.txt                  totais, regras e alvo
│   ├── pmd-xml.log / pmd-html.log / cpd.log
└── metrics/
    ├── metrics-4.8.196-2026-12-13-producao.xml   oficial (produção-only)
    ├── metrics-4.8.196-2026-12-03-escopo-amplo.xml  auxiliar (inclui testes)
    ├── resumo.txt                  valores e comparação antes → depois
    └── LEIA-ME.md                  proveniência, validação e limitações
```

## 3. Reprodutibilidade

### Comportamento

```bash
export JAVA_HOME=/tmp/opencode/jdk17
export PATH="$JAVA_HOME/bin:$PATH"

./mvnw -B -DskipTests compile
./mvnw -B test
./mvnw -B -Dtest=ClasspathOrderTest,ClasspathFinderTest,ClassLoaderFinderOrderTest,ClasspathOrderEquinoxSystemBundlesTest test
```

### Ferramentas

- **Checkstyle:** rodar com JDK 21; o runner adaptado está em
  `quality-reports/section12/scripts/checkstyle/` (`pom.xml`, `checkstyle.xml`,
  `suppressions.xml`). O log com JDK 17 está em `checkstyle-jdk17-falha.log`.
- **PMD/CPD:** `maven-pmd-plugin` 3.28.0 / PMD 7.17.0, ruleset padrão;
  gerou 185 achados, compatível com o baseline histórico da Seção 10.
- **SpotBugs:** `spotbugs-maven-plugin` 4.10.5.0, `effort=Max`, `threshold=Low`.
- **CK:** 0.7.0, sobre `src/main/java`.
- **cloc:** 2.12 (o histórico usava 2.11; desvio registrado; os totais batem com
  o TLOC histórico de 27.402).

## 4. Consistência com a Seção 10

| Item | Seção 10 | Seção 12 (este baseline) | Situação |
|---|---|---|---|
| Checkstyle | 418 warnings | 418 warnings | confere |
| PMD | 186 linhas no CSV (185 achados) | 185 achados | confere |
| SpotBugs | 374 linhas no CSV (373 achados) | 373 achados | confere |
| cloc/TLOC | 27.402 | 27.402 | confere |
| CK `ClasspathOrder` | WMC 134 / LOC 379 | WMC 134 / LOC 379 | confere |

## 5. Pendências

- **Metrics produção-only:** CONCLUÍDO em 2026-12-13
  (`metrics/metrics-4.8.196-2026-12-13-producao.xml`), com a mesma configuração
  do “depois”. O XML de escopo amplo continua só como auxiliar.
- **Pipeline reproduzível:** `quality-reports/section12/comandos-secao12.sh`
  roda CK, cloc, Checkstyle, PMD/CPD, SpotBugs e os testes, e chama
  `scripts/resumo_ferramentas.py` para gerar `achados.csv`/`resumo.txt`.
  Use `--out` diferente de `section12/antes`; o script bloqueia sobrescrever
  o baseline.
- **Testes de caracterização / `EmptyCatchBlock` / PR:** decisões em aberto,
  registradas no `HANDOFF-PARTE-A.md` e no `HANDOFF.md`.
