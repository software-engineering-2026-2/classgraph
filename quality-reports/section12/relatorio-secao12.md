# Seção 12 — Evolução / Refatoração — ClassGraph 4.8.196

> **Status em 2026-12-10:** Parte A integrada em `feat/refactorings` no commit
> `f1a656c1`; medição “depois” concluída em `depois/`; relatório preenchido.
> Em 2026-12-13 chegaram os dois XMLs do Metrics produção-only (`antes/metrics/`
> e `depois/metrics/`), e as linhas do Metrics foram preenchidas; nenhum PR foi
> aberto e o destino/base do PR permanece em aberto. Baseline: `8f16afe2` (tag
> `classgraph-4.8.196`).

## 1. Contexto e objetivo

- Projeto: ClassGraph **4.8.196**, commit base **`8f16afe2`**.
- Objetivo: refatorar um problema de manutenibilidade diagnosticado na Seção 10,
  aplicando pelo menos 5 refactorings do catálogo de Fowler.
- Alvo principal:
  `nonapi.io.github.classgraph.classpath.ClasspathOrder.addClasspathEntry(Object, ClassLoader, ScanSpec, LogNode)`,
  em `src/main/java/nonapi/io/github/classgraph/classpath/ClasspathOrder.java`.
- A Parte A entregou 9 commits: 1 de testes de caracterização (`135e532e`) e 8 de
  refatoração (`1f8f1e2e` … `f1a656c1`). A Parte B mediu o “depois”, consolidou
  as métricas e escreveu este relatório.
- Resultado geral: a suíte passou de **776/0/0/7** para **781/0/0/7**; os testes
  direcionados passaram de **15/0/0/3** para **20/0/0/3**. O método alvo caiu de
  **189 para 30 LOC** e de **WMC 72 para 11**. O custo foi churn alto e aumento de
  alguns avisos estruturais, detalhados abaixo.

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
| CK 0.7.0 | `ClasspathOrder` | WMC 134; LOC 379; NOM 13; LCOM* 0,7912; aninhamento 6 |
| CK 0.7.0 | `addClasspathEntry` | WMC 72; LOC 189; 4 parâmetros; aninhamento 6 |
| cloc 2.12 | `src/main/java` | 141 arquivos; **27.402** LOC; 25.090 comentários; 4.067 em branco |
| Metrics (Eclipse) | `src/main/java` | 13 pacotes; TLOC 27.402; `ClasspathOrder` WMC 115; `addClasspathEntry` VG 59, NBD 7, MLOC 211 |

### 2.1 Churn e a diferença entre **+31** e **+84**

O diff final tem **2 arquivos, 473 inserções e 199 remoções** (`672` linhas
alteradas no total; `596` na produção). Desse montante, o delta líquido padrão
(todas as linhas) é **+198 na produção** e **+274 no total**. O cloc mostra que
boa parte é comentário/Javadoc:

| Recorte (cloc) | Antes | Depois | Δ |
|---|---:|---:|---:|
| Código de produção | 27.402 | 27.433 | **+31** |
| Código do teste alterado (`ClasspathOrderTest.java`) | 64 | 117 | **+53** |
| **Código total (produção + teste alterado)** | 27.466 | 27.550 | **+84** |
| Comentários na produção | 25.090 | 25.243 | +153 |
| Em branco na produção | 4.067 | 4.081 | +14 |
| Comentários no teste | 35 | 52 | +17 |
| Em branco no teste | 9 | 15 | +6 |
| **Delta padrão da produção** | — | — | **+198** |
| **Delta padrão total** | — | — | **+274** |

Leitura correta:

- **+31** é o delta líquido de **código de produção**, sem testes, comentários ou
  linhas em branco. Não está perto de 100: é cerca de um terço do alvo.
- **+84** é o mesmo recorte de código, mas incluindo o teste de caracterização:
  `31 + 53 = 84`. É o valor mais próximo de “cerca de 100 LOC” quando se conta
  código de produção **e** teste.
- O delta padrão é **+198/+274**, acima de 100, porque inclui **+153** linhas de
  comentário/Javadoc na produção, **+17** no teste, **+14** em branco na produção
  e **+6** em branco no teste.
- O número `672` é **churn bruto** (soma de inserções e remoções), não delta
  líquido. Não deve ser comparado diretamente com “100 LOC”.

Portanto: **31 e 84 não competem**; são dois recortes. Se o critério for código
de produção, o resultado fica abaixo de ~100; se incluir o teste, +84 fica próximo;
se for o delta padrão, +198/+274 fica acima.

## 3. Medição “depois”

Medição em **2026-12-10** no `f1a656c1`, com o mesmo escopo, JDK 17, JDK 21 para
Checkstyle, versões e opções do “antes”. Artefatos em [`depois/`](depois/README.md).

| Ferramenta | Escopo | Antes | Depois | Δ | Leitura |
|---|---|---|---:|---:|---|
| Testes | suíte completa | 776/0/0/7 | **781/0/0/7** | +5 testes | 5 caracterizações novas |
| Testes direcionados | 4 classes | 15/0/0/3 | **20/0/0/3** | +5 testes | mesmos 3 skips |
| Checkstyle | `src/main/java` | 418 | **411** | **−7** | 7 avisos do método alvo removidos |
| PMD | `src/main/java` | 185 | **182** | **−3** | 2 `EmptyCatchBlock` + 1 `CollapsibleIf` |
| SpotBugs | `src/main/java` | 373 | **376** | **+3** | `RV_RETURN` +5, `REC_CATCH` −1, `NP` −1 |
| CPD | `src/main/java` | 0 | **0** | 0 | nenhum bloco duplicado detectado |
| CK | `ClasspathOrder` | WMC 134; LOC 379 | **WMC 135; LOC 405** | +1/+26 | complexidade redistribuída |
| CK | `addClasspathEntry` | WMC 72; LOC 189 | **WMC 11; LOC 30** | **−61/−159** | método virou orquestrador |
| cloc | `src/main/java` | 27.402 | **27.433** | **+31** | código de produção |
| Metrics | `addClasspathEntry` | VG 59; MLOC 211 | **VG 11; MLOC 41** | **−48/−170** | mesmo sinal do CK; ver §3.5 |

### 3.1 Comportamento

- Suíte completa: **781 testes, 0 falhas, 0 erros, 7 skips**; `BUILD SUCCESS`.
- Direcionados: **20 testes, 0 falhas, 0 erros, 3 skips**; `BUILD SUCCESS`.
- Os 776 testes originais continuam verdes; os 5 novos testes cobrem duplicatas,
  tipos de entrada, wildcard válido/ausente e `*` isolado.
- O teste de `*` é sensível ao ambiente/SO; não houve mudança de comportamento
  observável nos logs, cujas mensagens foram preservadas.

### 3.2 Checkstyle, PMD e SpotBugs

**Checkstyle:** 418 → **411** (−7). As reduções por regra foram `LineLength`,
`MethodLength`, `ExecutableStatementCount`, `JavaNCSS`, `CyclomaticComplexity`,
`NPathComplexity` e `NestedIfDepth`, uma cada. No método alvo, os **7 avisos**
desapareceram:

| Regra no alvo | Antes | Depois |
|---|---:|---:|
| `CyclomaticComplexity` | 72 | **0** |
| `NPathComplexity` | 817.240.320 | **0** |
| `MethodLength` | 229 | **0** |
| `ExecutableStatementCount` | 87 | **0** |
| `JavaNCSS` | 121 | **0** |
| `NestedIfDepth` | 4 | **0** |
| `LineLength` | 1 | **0** |

O arquivo `ClasspathOrder.java` ainda tem 4 avisos estruturais: `FileLength`
(707 → 905), `ConstantName`, uma `LineLength` antiga e `CyclomaticComplexity 20`
no overload privado de 4 argumentos (antes na linha 295, agora na 585). O último
não é novo; apenas mudou de posição.

**PMD:** 185 → **182** (−3). No alvo, 4 → **1**:

| Achado no alvo | Antes | Depois |
|---|---:|---:|
| `EmptyCatchBlock` | 3 | **1** |
| `CollapsibleIfStatements` | 1 | **0** |

O `EmptyCatchBlock` remanescente está em `addStandardClasspathEntry`
(`ClasspathOrder.java:467-469`) e é um fallback intencional com comentário
“Fall through”; foi mantido para preservar comportamento. O
`CollapsibleIfStatements` restante do projeto está fora do alvo.

**SpotBugs:** 373 → **376** (+3). É o principal custo da refatoração:

| Achado no alvo | Antes | Depois |
|---|---:|---:|
| `EI_EXPOSE_REP` | 2 | 2 |
| `RV_RETURN_VALUE_IGNORED_INFERRED` | 1 | **6** |
| `NP_LOAD_OF_KNOWN_NULL_VALUE` | 1 | **0** |
| `REC_CATCH_EXCEPTION` | 1 | **0** |
| **Total no alvo** | **5** | **8** |

Os dois achados de correção/estrutura do alvo foram eliminados: `NP` e `REC_CATCH`.
Porém, ao extrair os blocos de log para métodos auxiliares, cada auxiliar passou a
ter sua própria chamada `log.log(...)` com retorno ignorado; o SpotBugs passou a
reportar 6 `RV_RETURN` no alvo em vez de 1. No projeto, `RV_RETURN` foi de 54 para
59 e `REC_CATCH` caiu de 5 para 4; o saldo é +3. Isso é um efeito colateral
mensurável, não uma melhora de SpotBugs.

### 3.3 CK

| Nível | Métrica | Antes | Depois | Leitura |
|---|---|---:|---:|---|
| Classe | WMC | 134 | **135** | praticamente estável; complexidade redistribuída |
| Classe | LOC | 379 | **405** | +26 por Javadoc/auxiliares |
| Classe | NOM | 13 | **27** | +14 métodos extraídos |
| Classe | RFC | 49 | **63** | mais métodos no protocolo da classe |
| Classe | LCOM* | 0,7912 | **0,8730** | coesão piorou um pouco |
| Classe | aninhamento máximo | 6 | **4** | melhorou |
| Método | WMC | 72 | **11** | −61 |
| Método | LOC | 189 | **30** | −159 |
| Método | parâmetros | 4 | **4** | inalterado |
| Método | aninhamento | 6 | **1** | −5 |
| Método | comparações | 23 | **2** | −21 |
| Método | try/catch | 6 | **0** | −6 |
| Método | variáveis | 16 | **3** | −13 |
| Método | métodos invocados | 28 | **12** | −16 |

O aumento de NOM/RFC/LOC/LCOM* é esperado em Extração de Método: a complexidade
sai do método principal, mas aparece nos auxiliares. O ganho local é forte; o
ganho de classe é modesto ou até negativo em coesão bruta.

### 3.4 cloc

Produção: **141 arquivos, 27.433 LOC, 25.243 comentários, 4.081 em branco**.
Contra o baseline: **+31 LOC**, **+153 comentários**, **+14 em branco**.
O teste alterado foi de 64 para 117 LOC (+53), 35 para 52 comentários (+17) e
9 para 15 em branco (+6). A diferença entre +31 e +84 é exatamente esse +53 do
teste; o delta padrão +198/+274 inclui comentários e linhas em branco.

### 3.5 Metrics

A seção de Metrics está **fechada**. Os dois XMLs são produção-only, foram
exportados em 2026-12-13 com o mesmo projeto Eclipse (só `src/main/java`) e
passaram pela mesma validação:

| Critério | Antes (`8f16afe2`) | Depois (`f1a656c1`) |
|---|---|---|
| Métricas / pacotes (`NOP`) | 23 / 13 | 23 / 13 |
| Fontes = `src/main/java` | 141 = 141 | 141 = 141 |
| `TLOC` = cloc de produção | 27.402 = 27.402 | 27.433 = 27.433 |
| Pacotes de teste/dependência | nenhum | nenhum |
| `ClasspathOrder` × CK (NOM+NSM; NOF+NSF) | 13; 7 | 27; 7 |

- Arquivos, SHA-256 e valores: [`antes/metrics/`](antes/metrics/LEIA-ME.md) e
  [`depois/metrics/`](depois/metrics/LEIA-ME.md); a comparação completa está em
  [`antes/metrics/resumo.txt`](antes/metrics/resumo.txt).
- O XML de escopo amplo de 2026-12-03 continua só como auxiliar.
- A comparação usa os valores do plugin nos dois XMLs. Os agregados
  `avg`/`total` do plugin não são a média/soma simples dos valores listados,
  então nunca são misturados com valores recalculados.
- O XML não distingue os dois overloads de `addClasspathEntry`. O privado não
  mudou e tem VG 15 / NBD 5 / MLOC 61 nos dois XMLs, o que identifica o público
  (VG 59 → 11).

## 12.1 Refatorações realizadas

### 12.1.0 Mapa smell → commit → refactoring

| Commit | Smell / evidência | Refactoring Fowler | Efeito principal |
|---|---|---|---|
| `135e532e` | risco de regressão em URL/URI/File/Path, duplicatas e wildcard | Testes de caracterização | 5 testes + helper; +76 linhas |
| `1f8f1e2e` | parsing de URL e conversão de path dentro do método longo | Extract Method | `pathElementToString`, `toClasspathElementURL` |
| `fec816a6` | filtros repetidos e `if` colapsável | Extract Method + Consolidate Conditional Expression | `passesFilters` |
| `299929da` | ramo URL-like aninhado | Extract Method + Replace Nested Conditional with Guard Clauses | `addUrlOrFileClasspathEntry` |
| `30a38ddb` | ramo wildcard com muitos `if` | Extract Method + Guard Clauses | `addWildcardedDirEntries`, `addWildcardedDirEntry` |
| `e8d12ab8` | blocos de log duplicados | Consolidate Duplicate Conditional Fragments + Extract Method | `logFoundClasspathElement`, `logIgnoringDuplicateClasspathElement` |
| `f99086af` | caminho padrão ainda no método principal | Extract Method + Replace Temp with Query | `addStandardClasspathEntry` |
| `0f405dbf` | filtros carregavam URL desnecessária | Remove Parameter / Change Function Declaration | overloads de filtro; `NP` eliminado |
| `f1a656c1` | fallbacks UNC/URL e validação wildcard misturados | Extract Method + Decompose Conditional + Guard Clauses | `addUncClasspathEntry`, `getWildcardedDirError`; NPath do alvo zerado |

São **8 commits de refatoração** e **pelo menos 6 tipos** de refactoring do
catálogo (Extract Method, Consolidate Conditional Expression, Replace Nested
Conditional with Guard Clauses, Consolidate Duplicate Conditional Fragments,
Replace Temp with Query, Remove Parameter/Change Function Declaration). O commit
`f1a656c1` também usa Decompose Conditional.

### 12.1.1 Long Method e complexidade do método

**Problema:** o método público tinha 229 linhas, complexidade ciclomática 72,
NPath 817.240.320, WMC 72, LOC 189 e aninhamento 6 (Checkstyle/CK no baseline).
Era o cheiro dominante da Seção 10.

**Refatoração:** Extração em cadeia. O método público virou orquestrador:

```java
public boolean addClasspathEntry(final Object pathElement, final ClassLoader classLoader,
        final ScanSpec scanSpec, final LogNode log) {
    if (pathElement == null) {
        return false;
    }
    String pathElementStr = pathElementToString(pathElement);
    if (pathElementStr.isEmpty()) {
        return false;
    }
    pathElementStr = FastPathResolver.resolveFilePath(FileUtils.currDirPath(), pathElementStr);
    URL pathElementURL = null;
    boolean hasWildcardSuffix = false;
    if (pathElementStr.endsWith("/*") || pathElementStr.endsWith("\\*")) {
        hasWildcardSuffix = true;
        pathElementStr = pathElementStr.substring(0, pathElementStr.length() - 2);
    } else if (pathElementStr.equals("*")) {
        hasWildcardSuffix = true;
        pathElementStr = "";
    } else {
        pathElementURL = toClasspathElementURL(pathElement, pathElementStr, log);
    }
    if (pathElementURL != null || pathElement instanceof URI || pathElement instanceof File
            || pathElement instanceof Path) {
        return addUrlOrFileClasspathEntry(pathElement, pathElementURL, pathElementStr, classLoader, scanSpec,
                log);
    }
    if (hasWildcardSuffix) {
        return addWildcardedDirEntries(pathElementStr, classLoader, scanSpec, log);
    }
    return addStandardClasspathEntry(pathElementStr, classLoader, scanSpec, log);
}
```

**Resultado:** WMC **72 → 11**, LOC **189 → 30**, aninhamento **6 → 1**,
comparações **23 → 2**, try/catch **6 → 0**, variáveis **16 → 3** e métodos
invocados **28 → 12**. No Checkstyle, os 7 avisos do alvo desapareceram
(incluindo `CyclomaticComplexity` 72 e `NPathComplexity` 817.240.320).

**Custo:** o WMC da classe ficou em **135** (praticamente igual a 134): a
complexidade foi distribuída, não eliminada. O arquivo cresceu para 905 linhas
(`FileLength` 707 → 905) e o `ClasspathOrder` passou a ter 27 métodos.

### 12.1.2 Condicionais aninhadas e decomposição

**Problema:** `NestedIfDepth` 4 no ramo wildcard (linha 530 do baseline) e
aninhamento máximo 6 no método. O ramo URL-like também concentrava decisões de
tipo, parsing e fallback.

**Refatoração:** Guard clauses em `addWildcardedDirEntries`,
`addWildcardedDirEntry`, `addUrlOrFileClasspathEntry`, `addStandardClasspathEntry`
e `getWildcardedDirError`; `f1a656c1` decompôs os fallbacks de URL e o tratamento
UNC.

**Resultado:** o aviso `NestedIfDepth` do alvo foi para **0**; o aninhamento CK do
método caiu de **6 para 1** e o da classe de **6 para 4**. No projeto,
`NestedIfDepth` caiu de **24 para 23**.

### 12.1.3 Código duplicado e fragmentos condicionais

**Problema:** filtros repetidos (`filter(...)`) e blocos de log duplicados nos
ramos; PMD apontava `CollapsibleIfStatements` e três `EmptyCatchBlock` no alvo.

**Refatoração:** `passesFilters` centraliza a decisão de filtro; `e8d12ab8`
consolidou os fragmentos condicionais de log em
`logFoundClasspathElement`/`logIgnoringDuplicateClasspathElement`; `fec816a6`
consolidou a condição colapsável.

**Resultado:** PMD no alvo **4 → 1**: `CollapsibleIfStatements` **1 → 0** e
`EmptyCatchBlock` **3 → 1**. O CPD permaneceu em **0 duplicações** nos dois
momentos, então não há evidência de CPD para “duplicação” — o ganho é o
`CollapsibleIf` e a eliminação estrutural dos logs repetidos.

**Limitação:** o `EmptyCatchBlock` de `addStandardClasspathEntry:467-469`
permanece; é o `catch` vazio com “Fall through”. Não foi alterado para não mudar
o comportamento.

### 12.1.4 Variáveis temporárias e parâmetro obsoleto

**Problema:** o caminho padrão ainda misturava filtros, resolução de path,
duplicatas e log; `Replace Temp with Query` era aplicável. Os filtros de wildcard
e padrão carregavam uma URL que não era necessária.

**Refatoração:** `f99086af` extraiu `addStandardClasspathEntry` e trocou
temporárias por consultas; `0f405dbf` removeu o parâmetro de URL dos filtros
(Remove Parameter na 1ª ed.; Change Function Declaration na 2ª ed.).

**Resultado:** o `NP_LOAD_OF_KNOWN_NULL_VALUE` do alvo desapareceu; o método alvo
ficou com **3 variáveis** (antes 16) e **2 comparações** (antes 23). Os 4
parâmetros públicos foram mantidos.

### 12.1.5 Testes de caracterização

**Commit:** `135e532e` (+76 linhas; +53 LOC de código no teste).

Os 5 testes novos cobrem:

1. duplicatas de classpath;
2. todos os tipos de entrada (String, URL, URI, File, Path);
3. wildcard de diretório válido;
4. wildcard de diretório ausente;
5. entrada `*` isolada.

Também foi adicionado o helper `assertClasspathEntryAdded`. A suíte passou de
**776** para **781** testes e os direcionados de **15** para **20**, sem novas
falhas/erros. O teste de `*` é sensível ao ambiente; isso está registrado como
risco.

### 12.1.6 Limitações e smells não resolvidos

- **Metrics:** confirma o ganho local (VG 59 → 11, MLOC 211 → 41) e a
  redistribuição na classe (WMC 115 → 125, NOM 12 → 19, NSM 1 → 8). Métricas
  de pacote e de projeto não mudaram.
- **`EmptyCatchBlock`:** resta 1 no alvo, em `addStandardClasspathEntry:467-469`.
- **SpotBugs:** `NP` e `REC_CATCH` do alvo foram removidos, mas
  `RV_RETURN_VALUE_IGNORED_INFERRED` subiu de 1 para 6 no alvo (54 → 59 no
  projeto) por causa dos logs extraídos; `EI_EXPOSE_REP` permanece 2 no alvo
  (64 no projeto).
- **`FileLength` / Large Class:** o arquivo cresceu de 707 para 905 linhas e a
  classe foi de 13 para 27 métodos. O smell estrutural não foi resolvido.
- **Coesão:** LCOM* subiu de 0,7912 para 0,8730; RFC de 49 para 63. A extração
  melhorou o método, mas não a coesão global da classe.
- **Churn:** +31 LOC de produção e +84 LOC de código total; o delta padrão é
  +198/+274. A leitura está detalhada em §2.1.
- **PR:** nenhum PR foi aberto; decisão de base/head e merge/upstream segue
  pendente.

## 12.2 Análise das métricas pós-refatoração

### 12.2.1 Tabela consolidada

| Nível | Métrica | Antes | Depois | Δ / leitura |
|---|---|---|---:|---|
| Projeto | TLOC (cloc) | 27.402 | **27.433** | +31 LOC de produção |
| Projeto | TLOC (Metrics) | 27.402 | **27.433** | +31; igual ao cloc |
| Projeto | NOP/NOC/NOI/ciclos (Metrics) | 13 / 217 / 28 / 1 (12 pacotes) | **13 / 217 / 28 / 1 (12 pacotes)** | estável |
| Projeto | métodos / VG médio (Metrics) | 2.097 / 3,578 | **2.111 / 3,558** | +14 métodos; média cai um pouco |
| Pacote | CA/CE (`classpath`, Metrics) | 26 / 7 | **26 / 7** | estável |
| Pacote | RMI/RMA/RMD (`classpath`, Metrics) | 0,212 / 0 / 0,788 | **0,212 / 0 / 0,788** | estável |
| Classe | WMC | 134 | **135** | +1; redistribuição |
| Classe | NOM | 13 | **27** | +14 métodos |
| Classe | LCOM* | 0,7912 | **0,8730** | coesão piorou um pouco |
| Classe | NOF | 7 | **7** | estável |
| Classe | RFC | 49 | **63** | +14 |
| Classe | LOC | 379 | **405** | +26 |
| Classe | aninhamento | 6 | **4** | −2 |
| Classe | DIT | 1 | **1** | estável |
| Classe | NSC (Metrics) | 0 | **0** | estável |
| Classe | WMC (Metrics) | 115 | **125** | +10; redistribuição (escala diferente do CK) |
| Classe | NOM / NSM (Metrics) | 12 / 1 | **19 / 8** | +7 / +7; soma = NOM do CK |
| Classe | LCOM (Metrics) | 0,817 | **0,822** | +0,005; coesão praticamente igual |
| Classe | NOF / NSF (Metrics) | 6 / 1 | **6 / 1** | estável |
| Método | VG (Metrics) | 59 | **11** | **−48** |
| Método | NBD (Metrics) | 7 | **2** | **−5** |
| Método | MLOC (Metrics) | 211 | **41** | **−170** |
| Método | WMC | 72 | **11** | −61 |
| Método | LOC | 189 | **30** | −159 |
| Método | PAR | 4 | **4** | estável |
| Método | aninhamento | 6 | **1** | −5 |
| Método | comparações | 23 | **2** | −21 |
| Método | try/catch | 6 | **0** | −6 |
| Método | variáveis | 16 | **3** | −13 |
| Método | métodos invocados | 28 | **12** | −16 |
| Alvo | Checkstyle `CyclomaticComplexity` | 72 | **0** | aviso removido |
| Alvo | Checkstyle `NPathComplexity` | 817.240.320 | **0** | aviso removido |
| Alvo | Checkstyle `MethodLength` | 229 | **0** | aviso removido |
| Alvo | Checkstyle `ExecutableStatementCount` | 87 | **0** | aviso removido |
| Alvo | Checkstyle `JavaNCSS` | 121 | **0** | aviso removido |
| Alvo | Checkstyle `NestedIfDepth` | 4 | **0** | aviso removido |
| Alvo | PMD `EmptyCatchBlock` | 3 | **1** | resta 1 |
| Alvo | PMD `CollapsibleIfStatements` | 1 | **0** | removido |
| Alvo | SpotBugs `NP_LOAD_OF_KNOWN_NULL_VALUE` | 1 | **0** | removido |
| Alvo | SpotBugs `REC_CATCH_EXCEPTION` | 1 | **0** | removido |
| Alvo | SpotBugs `RV_RETURN_VALUE_IGNORED_INFERRED` | 1 | **6** | piorou |
| Alvo | SpotBugs `EI_EXPOSE_REP` | 2 | **2** | estável |
| Alvo | SpotBugs total | 5 | **8** | +3 |
| Projeto | SpotBugs total | 373 | **376** | +3 |
| Projeto | PMD total | 185 | **182** | −3 |
| Projeto | Checkstyle total | 418 | **411** | −7 |
| Projeto | cloc código | 27.402 | **27.433** | +31 |

### 12.2.2 Análise crítica

**O que melhorou de forma objetiva:**

- O método alvo deixou de ser um “faz-tudo”: WMC 72 → 11, LOC 189 → 30,
  aninhamento 6 → 1. Os 7 avisos do Checkstyle no método desapareceram.
- O `CollapsibleIfStatements` e dois dos três `EmptyCatchBlock` do alvo sumiram;
  o `NP_LOAD_OF_KNOWN_NULL_VALUE` e o `REC_CATCH_EXCEPTION` do alvo também.
- A suíte ganhou 5 testes de caracterização e continua 100% verde
  (781/0/0/7; direcionados 20/0/0/3).
- O delta de código de produção é **+31**; com o teste, **+84**. O número +84 é
  o que mais se aproxima de “~100 LOC” quando se conta código total; +31 é
  honestamente abaixo se o recorte for só produção.

**O que piorou ou ficou estável:**

- O SpotBugs total subiu **373 → 376** e o alvo **5 → 8**. A causa é a
  multiplicação de `RV_RETURN_VALUE_IGNORED_INFERRED` (1 → 6 no alvo) após
  extrair os logs. É um efeito colateral mensurável; não foi mascarado.
- O arquivo cresceu para 905 linhas (`FileLength` 707 → 905), a classe passou de
  13 para 27 métodos, RFC 49 → 63 e LCOM* 0,7912 → 0,8730. A complexidade foi
  redistribuída; o WMC da classe ficou praticamente igual (134 → 135).
- O delta padrão é **+198** na produção e **+274** no total, acima de 100. A
  diferença em relação a +31/+84 é comentário/Javadoc e teste, como detalhado em
  §2.1.
- O Metrics confirma o CK de outro jeito: no método, VG 59 → 11, NBD 7 → 2 e
  MLOC 211 → 41. Na classe, o WMC sobe 115 → 125 e NOM+NSM vai de 13 para 27
  (a complexidade foi redistribuída, não eliminada). LCOM quase não muda
  (0,817 → 0,822). Pacote e projeto ficam estáveis: CA/CE 26/7, RMI/RMA/RMD,
  NOC/NOI e o único ciclo de 12 pacotes não mudam. É o esperado de uma
  refatoração local, que não mexe em dependências entre pacotes.

**Conclusão:** a refatoração atinge bem o objetivo local de reduzir Long Method,
complexidade e aninhamento, com testes verdes e menos avisos de Checkstyle/PMD.
O preço é churn alto, aumento de métodos/FileLength e um SpotBugs pior em
`RV_RETURN`. O relatório assume esse trade-off em vez de vender apenas o ganho
do método.

## 12.3 Ferramentas, comandos e relatórios

### Versões

| Ferramenta | Versão / forma de uso |
|---|---|
| Checkstyle | 14.3.0 via `maven-checkstyle-plugin` 3.6.0 (JDK 21) |
| PMD / CPD | 7.17.0 via `maven-pmd-plugin` 3.28.0 |
| SpotBugs | 4.10.5 via `spotbugs-maven-plugin` 4.10.5.0 (`effort=Max`, `threshold=Low`) |
| CK | 0.7.0 |
| cloc | 2.12 |
| Maven | 3.9.16 (wrapper do projeto) |
| JDK de build/testes | Temurin 17.0.21.1 |
| JDK do Checkstyle | OpenJDK 21 |

### Comandos

```bash
export JAVA_HOME=/tmp/opencode/jdk17
export PATH="$JAVA_HOME/bin:$PATH"

./mvnw -B -DskipTests compile
./mvnw -B test
./mvnw -B -Dtest=ClasspathOrderTest,ClasspathFinderTest,ClassLoaderFinderOrderTest,ClasspathOrderEquinoxSystemBundlesTest test
```

Pipeline completo:

```bash
bash quality-reports/section12/comandos-secao12.sh \
  --repo /tmp/opencode/classgraph-after \
  --out quality-reports/section12/depois \
  --label "DEPOIS"
```

- O Checkstyle é rodado com JDK 21; o resumo detecta dinamicamente o intervalo
  do método alvo (no “depois”, linhas 766–804; no “antes”, 377–606).
- O script baixa CK e cloc 2.12 para `/tmp/opencode` se necessário.
- O “depois” usa o mesmo escopo `src/main/java`, `minimumPriority=5`,
  `effort=Max`, `threshold=Low` e exclusões do “antes”.

### Relatórios e diffs

- Baseline bruto: [`antes/`](antes/README.md).
- Depois bruto: [`depois/`](depois/README.md).
- Checkstyle do alvo: [`depois/checkstyle/resumo.txt`](depois/checkstyle/resumo.txt).
- PMD do alvo: [`depois/pmd/resumo.txt`](depois/pmd/resumo.txt).
- SpotBugs do alvo: [`depois/spotbugs/resumo.txt`](depois/spotbugs/resumo.txt).
- CK do alvo: [`depois/ck/resumo.txt`](depois/ck/resumo.txt).
- Comportamento: [`depois/comportamento/resumo.txt`](depois/comportamento/resumo.txt).
- cloc: [`depois/cloc/resumo.txt`](depois/cloc/resumo.txt).
- Metrics: [`antes/metrics/resumo.txt`](antes/metrics/resumo.txt) (com a
  comparação), [`depois/metrics/resumo.txt`](depois/metrics/resumo.txt) e os
  LEIA-ME de cada pasta.
- Diffs por commit: `git show <commit>` (lista em §12.1.0).
- Diff final: `git diff 8f16afe2..HEAD`.
- Churn: `git diff --stat 8f16afe2..HEAD` (2 arquivos; 473+/199−; 672 linhas
  alteradas) e `git diff --numstat`.
- Checksums: [`depois/SHA256SUMS`](depois/SHA256SUMS).

## 4. Critérios de aceite

- [x] Pelo menos 5 refactorings diferentes do catálogo de Fowler — 8 commits,
  pelo menos 6 tipos.
- [x] Churn/delta reportado com recortes: +31 LOC de produção, +84 LOC de código
  total, +198/+274 de delta padrão e 672 de churn bruto. O +31 não atinge ~100;
  o +84 fica próximo; o delta padrão supera.
- [x] Motivação explícita por smell/ferramenta.
- [x] Métricas antes/depois no mesmo escopo, inclusive Metrics.
- [x] Suíte passando: 781/0/0/7 (baseline 776/0/0/7).
- [x] Relatório com problema, solução e diff para cada modificação.
- [x] Testes de caracterização adicionados (5).
- [x] Metrics produção-only do “antes” e do “depois” — recebidos e validados
  (2026-12-13).
- [ ] PR — nenhum PR aberto; decisão de base/head e merge/upstream pendente.

## 5. Limitações e riscos

- **Metrics:** antes e depois produção-only recebidos. O XML de escopo amplo
  inclui testes/dependências e não serve como par. Os agregados
  `avg`/`total` do plugin não são a média/soma simples dos valores listados;
  comparar pelo mesmo critério nos dois XMLs. Não inventar valores.
- **SpotBugs:** o total piorou (+3) e o alvo piorou (5 → 8) por `RV_RETURN`;
  registrar como custo, não como ganho.
- **`EmptyCatchBlock`:** resta 1 no alvo; é fallback intencional.
- **`FileLength`/Large Class:** arquivo 905 linhas e 27 métodos; o smell
  estrutural permanece.
- **Churn:** a extração + Javadoc + testes geram churn alto; o delta líquido de
  código é +31/+84, mas o padrão é +198/+274. Não comparar 672 com ~100 sem
  explicar o recorte.
- **Ambiente:** o teste de `*` é sensível ao SO; os 7 skips são preexistentes.
- **PR:** nenhum PR criado; sem decisão de base/head e fork/upstream; não fazer
  push/merge de código sem confirmação humana.
