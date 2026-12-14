# Handoff — Seção 12 (Evolução / Refatoração) — ClassGraph 4.8.196

Documento de passagem para quem for executar e escrever a Seção 12 da 3ª entrega de Engenharia de Software. Consolida o contexto do repositório, o alvo escolhido, os smells que motivam a refatoração, os refactorings do Fowler previstos, o protocolo de comparação antes/depois e o que ainda depende dos resultados da Seção 10.

Criado em 2026-12-06.

> **Status 2026-12-07:** baseline “antes” concluído em `section12/antes/` (exceto o rerun produção-only do Metrics). Ver [`HANDOFF-PARTE-A.md`](HANDOFF-PARTE-A.md) para a Parte A e [`antes/README.md`](antes/README.md) para o índice dos artefatos.
>
> **Status 2026-12-13:** os dois XMLs do Metrics produção-only chegaram e foram validados: “antes” (`8f16afe2`) em [`antes/metrics/`](antes/metrics/LEIA-ME.md) e “depois” (`f1a656c1`) em [`depois/metrics/`](depois/metrics/LEIA-ME.md). Os dois têm 141 fontes = `src/main/java` e `NOP=13`, com `TLOC` 27.402 → 27.433. As linhas do Metrics na §7 estão preenchidas. Nenhuma pendência de medição.

## 0. Modelo de branches e divisão da equipe

| Branch | Papel | Pode conter |
|---|---|---|
| `docs/quality-reports` | Handoffs, relatórios, medições e scripts de análise | `quality-reports/**` |
| `feat/refactorings` | Código da Seção 12 | `src/main/java/**`, testes e, se indispensável, `pom.xml` |
| `main` | Base imutável da entrega (`8f16afe2`, 4.8.196) | Apenas o release original |

- Código nunca vai para `docs/quality-reports`; handoff/relatório nunca vai para `feat/refactorings`; não commitar em `main`.
- **Parte A — Maria Luisa:** refatoração do alvo principal `ClasspathOrder.addClasspathEntry`. Handoff dedicado em [`HANDOFF-PARTE-A.md`](HANDOFF-PARTE-A.md).
- **Parte B — Rafael:** baseline antes/depois, métricas, tabela, relatório e refatoração complementar opcional. Handoff dedicado em [`HANDOFF-PARTE-B.md`](HANDOFF-PARTE-B.md).
- Ordem: B começa com o baseline no `8f16afe2` (CP0); A refatora em seguida; B mede o “depois” e fecha o relatório no fim (CP3).

## 1. Resumo executivo

- Objetivo: refatorar o ClassGraph 4.8.196 para eliminar um problema de manutenibilidade já diagnosticado, com cerca de 100 LOC de mudança e pelo menos 5 refactorings diferentes do catálogo do Fowler.
- Alvo principal: `nonapi.io.github.classgraph.classpath.ClasspathOrder.addClasspathEntry(Object, ClassLoader, ScanSpec, LogNode)`, em `src/main/java/nonapi/io/github/classgraph/classpath/ClasspathOrder.java:377-606`.
- Motivação: smells documentados na Seção 10 (Long Method / Complex Method, condicionais aninhadas, `EmptyCatchBlock`, `CollapsibleIfStatements` e `NP_LOAD_OF_KNOWN_NULL_VALUE`), não o plugin de métricas.
- O plugin Metrics entra como ferramenta de comparação antes/depois. A tabela da Seção 10.1 veio do módulo 5.0 e não serve como “antes”; o “antes” da Seção 12 é um novo baseline no 4.8.196, no mesmo escopo e configuração do “depois”.
- Complemento opcional: `io.github.classgraph.AnnotationInfoList.handleRepeatableAnnotations`, em `src/main/java/io/github/classgraph/AnnotationInfoList.java:199` (a Figura 1 da Seção 10.3), caso o diff líquido ou o número de refactorings fique abaixo do alvo.

## 2. Estado atual e restrições

- Repositório: `/home/rafael/classgraph`.
- Versão: 4.8.196.
- Commit base: `8f16afe2a8483bd8e5f020da31e9b870fb267f4c` (`8f16afe2`).
- Branch base: `main`.
- Working tree: apenas `quality-reports/` não rastreado; `src/` e `pom.xml` sem alterações.
- Restrição explícita: usar sempre o 4.8.196. Ignorar o checkout 5.0.0-SNAPSHOT e o módulo `classgraph-classpath`.
- Java: o `pom.xml` exige JDK 8–20 (`requireJavaVersion [1.8,21)`). O baseline usou Temurin 17.0.21.1 em `/tmp/opencode/jdk17` (exporte `JAVA_HOME` e `PATH` antes de compilar/testar). O Checkstyle 14.3.0 exige JDK 21 (`/usr/lib/jvm/java-21-openjdk-amd64`) e é rodado à parte; não misture com o build/testes.
- Maven Wrapper: 3.9.16.
- Suíte de testes: 386 arquivos em `src/test/java`; o baseline executou 776 testes (0 falhas).

## 3. Alvo principal e motivação por smell

Arquivo: `src/main/java/nonapi/io/github/classgraph/classpath/ClasspathOrder.java`.
Método: `public boolean addClasspathEntry(Object pathElement, ClassLoader classLoader, ScanSpec scanSpec, LogNode log)`, linhas 377–606 (230 linhas físicas).

| Fonte | Achado no alvo | Uso |
|---|---|---|
| Checkstyle | `CyclomaticComplexity` 72, `NPathComplexity` ≈ 8,2×10⁸, `MethodLength` 229 linhas | Sintoma principal de Complex Method / Long Method |
| CK | WMC 72, LOC 189, `maxNestedBlocksQty` 6, 4 parâmetros | Confirma complexidade e aninhamento no nível do método |
| PMD | 3 `EmptyCatchBlock` (linhas 427–429, 443–445, 588–590) e 1 `CollapsibleIfStatements` (450–452) | Smells complementares dentro do mesmo método |
| SpotBugs | `NP_LOAD_OF_KNOWN_NULL_VALUE` (linha 487) | Sintoma de fluxo de null difícil de seguir |

Contexto da classe: `ClasspathOrder` tem WMC 134, LOC 379 e LCOM* 0,79 no CK. O método público concentra boa parte da complexidade da classe.

Alvo complementar, se necessário: `AnnotationInfoList.handleRepeatableAnnotations` (`AnnotationInfoList.java:199`), com WMC 17, LOC 44, `maxNestedBlocksQty` 10 e 5 parâmetros no CK. É a Figura 1 da Seção 10.3 (ifs aninhados em até 7 níveis).

## 4. Refactorings planejados (catálogo Fowler)

| # | Refactoring | Onde aplicar | Efeito esperado |
|---|---|---|---|
| 1 | Extract Method | Parsing de URL/URI/File/Path (416–455), ramo URL-like (456–480), wildcard (481–547) e caminho padrão (548–605) | Reduz o método principal a um orquestrador com guard clauses |
| 2 | Replace Nested Conditional with Guard Clauses | Métodos auxiliares extraídos e fim do método principal | Remove `else` após `return` e achata o aninhamento |
| 3 | Decompose Conditional | Condições de filtro, wildcard e conversão de URL | Cada condição complexa vira um método nomeado |
| 4 | Consolidate Conditional Expression | `pathElementURL == null` + `log != null` (450–452); dois `filter(...)` seguidos (458, 487–488, 559–560) | Elimina o `CollapsibleIfStatements` e centraliza o filtro em `passesFilters(...)` |
| 5 | Replace Temp with Query / Introduce Explaining Variable | `pathElementStrWithoutSuffix`, `hasSuffix`, `pathElementResolved` | Torna explícito o papel de cada variável |
| 6 | Consolidate Duplicate Conditional Fragments | Blocos repetidos de log “Found classpath element” / “Ignoring duplicate classpath element” | Reduz duplicação e prepara a extração do log |
| 7 | Extract Class (opcional) | Pequeno helper de path/log, se precisar de mais LOC ou coesão | Move responsabilidades para fora do `ClasspathOrder` |

Os itens 1–6 já fornecem 6 refactorings distintos, acima do mínimo de 5.

## 5. O que precisa dos resultados da Seção 10

A Seção 10 não é o “antes” da Seção 12. Ela é a fonte dos sintomas, dos alvos e do formato de apresentação. O “antes” da Seção 12 é um baseline novo no 4.8.196, no mesmo escopo e configuração do “depois”.

| Item | Para quê | Onde está hoje | Status |
|---|---|---|---|
| Relatório de bad smells (S01–S12) + `bad-smells.csv` | Escolher e justificar o smell alvo | `quality-reports/bad-smells/` | disponível |
| Relatório PMD + `achados.csv` + XML | Motivar `EmptyCatchBlock` e `CollapsibleIfStatements` | `quality-reports/pmd/` | disponível |
| Relatório SpotBugs + `achados.csv` + XML | Motivar `NP_LOAD_OF_KNOWN_NULL_VALUE` | `quality-reports/spotbugs/` | disponível |
| CK `class.csv`/`method.csv` + resumo | Baseline de WMC/LOC/aninhamento e comparação | `quality-reports/metrics/` | disponível |
| Checkstyle bruto (XML/HTML/CSV) + configuração/versão | Motivar `CyclomaticComplexity`/`NPathComplexity`/`MethodLength` e comparar | `quality-reports/section12/antes/checkstyle/` | CONCLUÍDO — 418 warnings; alvo em `resumo.txt` |
| Metrics plugin baseline 4.8.196 | Comparação antes/depois no mesmo escopo | `quality-reports/section12/antes/metrics/` | CONCLUÍDO — `metrics-4.8.196-2026-12-13-producao.xml`, validado (2026-12-13); o XML de escopo amplo fica como auxiliar |
| Metrics plugin depois, 4.8.196 | Comparação | `quality-reports/section12/depois/metrics/` | CONCLUÍDO — `metrics-4.8.196-2026-12-13-producao.xml`, validado (2026-12-13) |
| Definição do escopo (pacotes/classes) | Garantir mesma configuração | seção 6 deste handoff | CONFIRMADO — produção-only (`src/main/java`); configuração do projeto Eclipse em `depois/metrics/LEIA-ME.md`, a mesma nos dois XMLs |
| Versões e comandos de todas as ferramentas | Reprodutibilidade | `section12/comandos-secao12.sh`, `section12/scripts/`, `quality-reports/README.md` | disponível |
| Testes/cobertura da Seção 11 | Preservação de comportamento | não estão neste checkout; há a suíte de 776 testes | PENDENTE, se aplicável |

### Direção de uso da Seção 10

- Usar os smells da Seção 10.2 e os avisos da 10.3 como motivação e guia dos refactorings.
- Usar a tabela da 10.1 apenas como referência de quais métricas coletar e como apresentá-las; não usar os valores como “antes”.
- Usar o Checkstyle da 10.3 como fonte dos números do alvo e, depois, rerodar o Checkstyle com a mesma configuração para comparar.
- Usar o CK e os relatórios de PMD/SpotBugs já existentes como evidência complementar e como baseline reprodutível.
- Quando o baseline do Metrics e o Checkstyle bruto chegarem, anexar os arquivos em `quality-reports/section12/antes/` e registrar versão, data e configuração.

## 6. Protocolo de comparação antes/depois

- Escopo sugerido para método/classe: `ClasspathOrder` e, para contexto, o pacote `nonapi.io.github.classgraph.classpath` (7 arquivos).
- Escopo sugerido para métricas de pacote (CA/CE, RMI/RMA/RMD): o mesmo pacote `nonapi.io.github.classgraph.classpath`.
- Escopo sugerido para métricas de projeto (TLOC/NCSS, NOC/NOI, ciclos): `src/main/java`.
- Incluir `classloaderhandler` só se quiser reproduzir o conjunto de pacotes da 10.1; isso dilui a mudança e não é necessário para o alvo.
- Medir o “antes” no commit `8f16afe2`, com a árvore limpa, antes de qualquer alteração.
- Medir o “depois” na branch de refatoração, com o mesmo JDK, a mesma versão das ferramentas, as mesmas opções e as mesmas exclusões (testes e código gerado).
- Guardar os relatórios brutos em `quality-reports/section12/antes/` e `quality-reports/section12/depois/`.
- Ferramentas e versões de referência: Checkstyle 14.3.0 (`maven-checkstyle-plugin` 3.6.0, exige JDK 21), PMD/CPD 7.17.0 (`maven-pmd-plugin` 3.28.0), SpotBugs 4.10.5 (`spotbugs-maven-plugin` 4.10.5.0), CK 0.7.0, cloc 2.12 (o histórico usava 2.11), Maven 3.9.16, JDK 17.

## 7. Template da tabela de métricas

| Nível | Métrica | Antes (4.8.196) | Depois | Δ | Leitura |
|---|---|---|---|---|---|
| Projeto | TLOC / NCSS | 27.402 (cloc) / PENDENTE (NCSS) | | | |
| Projeto | NOC / NOI / ciclos | 217 / 28 / 1 ciclo de 12 pacotes (Metrics) | 217 / 28 / 1 ciclo de 12 pacotes | 0 | estável |
| Pacote | CA / CE | 26 / 7 (`classpath`, Metrics) | 26 / 7 | 0 | estável; refatoração local |
| Pacote | RMI / RMA / RMD | 0,212 / 0 / 0,788 (`classpath`, Metrics) | 0,212 / 0 / 0,788 | 0 | estável |
| Classe | WMC / NOM / LCOM / NOF | 134 / 13 / 0,7912 / 7 (CK) | | | |
| Classe | DIT / NSC | 1 / 0 (Metrics) | 1 / 0 | 0 / 0 | estável |
| Classe | WMC / NOM+NSM / LCOM (Metrics) | 115 / 12+1 / 0,817 | 125 / 19+8 / 0,822 | +10 / +14 / +0,005 | complexidade redistribuída |
| Método | VG / NBD / PAR / MLOC (Metrics) | 59 / 7 / 4 / 211 | 11 / 2 / 4 / 41 | −48 / −5 / 0 / −170 | método virou orquestrador |
| Alvo | WMC, LOC e aninhamento do `addClasspathEntry` (CK) | 72 / 189 / 6 | | | |
| Alvo | Ciclomática / NPath / linhas (Checkstyle) | 72 / 817.240.320 / 229 | | | |
| Alvo | PMD `EmptyCatchBlock` / `CollapsibleIfStatements` | 3 / 1 | | | |
| Alvo | SpotBugs `NP_LOAD_OF_KNOWN_NULL_VALUE` | 1 | | | |

> As linhas do Metrics vêm dos dois XMLs produção-only de 2026-12-13
> (`antes/metrics/resumo.txt` traz a comparação). As linhas da classe e do
> alvo marcadas como CK/Checkstyle/PMD/SpotBugs continuam como baseline aqui;
> antes, depois e Δ de todas as linhas estão na tabela consolidada do
> `relatorio-secao12.md` §12.2.1.

## 8. Como interpretar as métricas

- Esperado: VG/NBD/MLOC do método e WMC/LOC/aninhamento do CK caem; Checkstyle do alvo cai; PMD `CollapsibleIfStatements` desaparece; SpotBugs `NP_LOAD_OF_KNOWN_NULL_VALUE` desaparece.
- WMC da classe pode apenas se redistribuir entre os novos métodos; se houver `Extract Class`, o WMC cai no `ClasspathOrder`, mas aparece no helper.
- Métricas de pacote podem ficar estáveis; isso é esperado num refactoring local. A análise crítica deve distinguir melhoria local de impacto global.
- Se alguma métrica não melhorar, registrar o motivo (redistribuição, insensibilidade da métrica, aumento de linhas por assinaturas/Javadoc, escopo diferente).
- A análise crítica deve dizer explicitamente quais métricas melhoraram, quais pioraram e quais ficaram estáveis, e por quê.

## 9. Plano de execução e checkpoints

1. Pré-requisitos: JDK 17 já disponível em `/tmp/opencode/jdk17` (exportar `JAVA_HOME`); confirmar `./mvnw -v` e a árvore limpa em `feat/refactorings` a partir de `8f16afe2`.
2. Criar/confirmar a branch `feat/refactorings` a partir de `8f16afe2`.
3. Baseline de comportamento: `./mvnw -B -DskipTests compile`; testes direcionados (`ClasspathOrderTest`, `ClasspathFinderTest`, `ClassLoaderFinderOrderTest`, `ClasspathOrderEquinoxSystemBundlesTest`); suíte completa `./mvnw -B test`. Registrar falhas pré-existentes.
4. Baseline de métricas e ferramentas no 4.8.196, no escopo definido; salvar em `quality-reports/section12/antes/`.
5. Refatorações incrementais, uma commitável por vez, compilando e rodando os testes direcionados a cada passo:
   - Commit 1: extrair `toClasspathElementURL(...)` (parsing e fallbacks de URL).
   - Commit 2: extrair `passesFilters(...)` e consolidar as condições de filtro.
   - Commit 3: extrair o ramo URL-like (`addUrlLikeClasspathEntry`) com guard clauses.
   - Commit 4: extrair o ramo wildcard (`addWildcardedDirEntries`) com guard clauses.
   - Commit 5: extrair o ramo padrão (`addStandardClasspathEntry`), trocar temps por queries/variáveis explicativas e confirmar que o `CollapsibleIfStatements` sumiu.
   - Commit 6 (opcional): `Extract Class` ou refatorar `handleRepeatableAnnotations` se o tamanho ou a quantidade de refactorings ainda não fechar.
6. Preservação de comportamento: rodar a suíte completa de novo e comparar com o baseline; preservar literalmente as mensagens de log; se necessário, adicionar testes de caracterização para wildcard, duplicatas e formas URL/URI/File/Path.
7. Verificação pós-refatoração: rerodar CK, Checkstyle, PMD e SpotBugs no arquivo/pacote alterado; receber o Metrics depois; preencher a tabela da seção 7.
8. Diffs e relatório: gerar um diff por commit (`git show <commit>` ou `git diff <anterior>..<commit>`) e o diff final (`git diff 8f16afe2..HEAD`); medir o tamanho com `git diff --stat`, `git diff --numstat` e cloc/CK antes/depois.
9. PR opcional: publicar a branch e abrir o PR para o fork do curso (`software-engineering-2026-2/classgraph`) ou para o upstream (`classgraph/classgraph`), conforme a decisão do grupo.

## 10. Estrutura do relatório da Seção 12

- Introdução: mapa smell → refactoring e justificativa da escolha do alvo.
- 12.1 Refatorações realizadas: uma subseção por modificação, com problema no código, ferramenta/regra de origem, o que foi feito, diff e resultado.
- 12.1.x Análise das métricas pós-refatoração: tabela antes/depois e análise crítica.
- 12.2 Ferramentas e relatórios: versões, comandos, links (gists/PR/commits) e diffs.
- Cada modificação deve ter um diff de versão do Git, como sugere o enunciado.

## 11. Critérios de aceite

- Pelo menos 5 refactorings diferentes do catálogo do Fowler.
- Mudança em torno de 100 LOC (reportar churn e delta líquido).
- Motivação explícita por smell/ferramenta (SpotBugs, PMD, CK, Checkstyle ou Metrics).
- Métricas antes/depois no mesmo escopo e configuração, com análise crítica.
- Suíte de testes passando (ou as mesmas falhas do baseline).
- Relatório com problema, solução e diff para cada modificação.
- PR apenas se o grupo decidir.

## 12. Decisões abertas e riscos

- JDK: JDK 17 disponível em `/tmp/opencode/jdk17`; em outra máquina, instalar um JDK 8–20 (preferir 17). Checkstyle exige JDK 21.
- ~100 LOC: extração de método tende a dar churn alto e delta líquido baixo. Checkpoint após o commit 5: medir; se o critério for delta líquido e estiver longe de 100, complementar com `handleRepeatableAnnotations` ou `Extract Class`.
- Escopo do Metrics: o baseline de 4.8.196 precisa ser o mesmo do depois; a tabela da Seção 10.1 (5.0) não serve como “antes”.
- Logs: são comportamento observável; preservar as mensagens.
- `EmptyCatchBlock`: corrigir os 3 do método pode mudar a saída de log; se a prioridade for preservação estrita, tratar como complemento separado.
- Testes de caracterização: decidir se serão adicionados para wildcard/duplicatas ou se basta a suíte existente.
- PR: decidir destino (fork do curso ou upstream) e se entra no escopo.

## 13. Pendências explícitas

- CONCLUÍDO: Checkstyle bruto (XML/HTML/CSV), configuração e resumo em `section12/antes/checkstyle/` (418 warnings; alvo 7).
- CONCLUÍDO: baseline de comportamento no `8f16afe2`: compilação OK; suíte 776/0/0/7; direcionados 15/0/0/3.
- CONCLUÍDO: baseline CK, PMD, SpotBugs e cloc em `section12/antes/`.
- CONCLUÍDO: pipeline reproduzível em `section12/comandos-secao12.sh` + `section12/scripts/resumo_ferramentas.py`.
- CONFIRMADO: escopo produção-only (`src/main/java`), sem testes/dependências.
- CONCLUÍDO (2026-12-13): rerun produção-only do Metrics no 4.8.196, em `section12/antes/metrics/`; o XML de escopo amplo fica como auxiliar.
- CONCLUÍDO (2026-12-13): Metrics depois da refatoração, produção-only, em `section12/depois/metrics/`.
- PENDENTE: decisão sobre testes de caracterização, empty catches e PR.
- CONCLUÍDO: JDK 17 disponível em `/tmp/opencode/jdk17`; Checkstyle usa JDK 21.

## 14. Links e caminhos

- Repositório: `/home/rafael/classgraph`.
- Relatórios da Seção 10: `/home/rafael/classgraph/quality-reports/`.
- Bad smells: `/home/rafael/classgraph/quality-reports/bad-smells/relatorio-bad-smells.md` e `bad-smells.csv`.
- SpotBugs: `/home/rafael/classgraph/quality-reports/spotbugs/relatorio-spotbugs.md` e `achados.csv`.
- PMD/CPD: `/home/rafael/classgraph/quality-reports/pmd/relatorio-pmd.md` e `achados.csv`.
- CK/cloc: `/home/rafael/classgraph/quality-reports/metrics/resumo-metricas.md`, `metricas-por-classe.csv`, `raw/class.csv`, `raw/method.csv`.
- Reprodução das ferramentas: `/home/rafael/classgraph/quality-reports/comandos.sh`.
- PDF da 2ª entrega (Seção 10.1, baseline do 5.0): `/home/rafael/Downloads/2ª Entrega.pdf`.
- PDF da 3ª entrega (Seção 10.3, Checkstyle no 4.8.196): `/home/rafael/Downloads/3ª Entrega.pdf`.
- Upstream: `https://github.com/classgraph/classgraph`.
- Fork do curso: `https://github.com/software-engineering-2026-2/classgraph`.
