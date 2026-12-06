# Análise de qualidade — ClassGraph 4.8.196

Análise estática do código de produção (`src/main/java`, 141 arquivos Java), com métricas (CK, cloc), detecção de bugs (SpotBugs), regras de estilo e duplicação (PMD/CPD) e bad smells confirmados manualmente. `src/` e `pom.xml` não foram alterados: os plugins foram invocados pela linha de comando. O plano seguido está em [`PLANO.md`](PLANO.md).

## Branches

- `docs/quality-reports`: handoffs, relatórios e medições (este diretório).
- `feat/refactorings`: código da Seção 12.
- `main`: base imutável da entrega (4.8.196, `8f16afe2`).

Código nunca entra em `docs/quality-reports`; relatórios/handoffs nunca entram em `feat/refactorings`. A divisão da Seção 12 está em [`section12/HANDOFF.md`](section12/HANDOFF.md) e o handoff da Parte B (Rafael) em [`section12/HANDOFF-PARTE-B.md`](section12/HANDOFF-PARTE-B.md). A Parte A é de Maria Luisa.

## Rastreabilidade

| Item | Valor |
|---|---|
| Repositório | ClassGraph (`/home/rafael/classgraph`) |
| Branch | `main` |
| Commit | `8f16afe2a8483bd8e5f020da31e9b870fb267f4c` (`8f16afe2`) |
| Versão | 4.8.196 (`pom.xml`) |
| Data da análise | 2026-10-29 |
| JDK | Temurin 17.0.21 (`/tmp/opencode/jdk17`) |
| Maven | 3.9.16 (Maven Wrapper do projeto) |
| CK | 0.7.0 (`ck-0.7.0-jar-with-dependencies.jar`, Maven Central) |
| cloc | 2.11 |
| SpotBugs | 4.10.5 via `spotbugs-maven-plugin` 4.10.5.0 (`effort=Max`, `threshold=Low`) |
| PMD | 7.17.0 via `maven-pmd-plugin` 3.28.0 (*ruleset* padrão do plugin, `minimumPriority=5`) + CPD |
| Python | 3.12.3, somente a biblioteca padrão |

## Reprodução

```bash
bash quality-reports/comandos.sh
```

O script define `JAVA_HOME` para o JDK 17, baixa o CK se necessário, roda cloc, CK, a compilação, SpotBugs, PMD (XML e HTML) e CPD, copia os artefatos para `*/raw/`, executa `gerar-resumos.py`, remove `target/` e confere `git status` e `git diff -- src pom.xml`. Os logs de cada etapa ficam em `*/raw/*.log`.

## Conteúdo

| Caminho | Descrição | Ferramenta utilizada |
|---|---|---|
| [`comandos.sh`](comandos.sh) | Script de reprodução | Bash |
| [`gerar-resumos.py`](gerar-resumos.py) | Gera os CSVs e o resumo de métricas a partir dos dados brutos | Python 3.12.3 |
| [`metrics/resumo-metricas.md`](metrics/resumo-metricas.md) | Definições, estatísticas, top classes/métodos, interpretação e limitações | CK 0.7.0, cloc 2.11 |
| [`metrics/metricas-por-classe.csv`](metrics/metricas-por-classe.csv) | 18 métricas CK de classe e 8 derivadas, por classe | CK 0.7.0 |
| `metrics/raw/` | `class.csv`, `method.csv` (CK), `cloc-by-file.csv`, logs | CK 0.7.0, cloc 2.11 |
| [`spotbugs/relatorio-spotbugs.md`](spotbugs/relatorio-spotbugs.md) | Relatório SpotBugs | SpotBugs 4.10.5 |
| [`spotbugs/achados.csv`](spotbugs/achados.csv) | 373 achados normalizados | SpotBugs 4.10.5 |
| `spotbugs/raw/` | `spotbugsXml.xml`, `spotbugs.html`, logs de compilação e análise | SpotBugs 4.10.5, Maven 3.9.16 |
| [`pmd/relatorio-pmd.md`](pmd/relatorio-pmd.md) | Relatório PMD + CPD | PMD 7.17.0, CPD 7.17.0 |
| [`pmd/achados.csv`](pmd/achados.csv) | 185 achados normalizados | PMD 7.17.0 |
| `pmd/raw/` | `pmd.xml`, `pmd.html`, `cpd.xml`, `cpd.html`, logs | PMD 7.17.0, CPD 7.17.0 |
| [`bad-smells/relatorio-bad-smells.md`](bad-smells/relatorio-bad-smells.md) | 12 bad smells confirmados (8 tipos), análise e falsos positivos | CK, SpotBugs, PMD, CPD + inspeção manual |
| [`bad-smells/bad-smells.csv`](bad-smells/bad-smells.csv) | Dados dos smells (curados manualmente) | CK, SpotBugs, PMD, CPD + inspeção manual |
| [`chart-data/`](chart-data/README.md) | CSVs *tidy* e sugestões de gráficos | Python 3.12.3 (a partir de CK, cloc, SpotBugs, PMD) |

## Resumo dos resultados

**Métricas.** O CK analisou 270 classes (incluindo aninhadas e anônimas) e 2121 métodos. O cloc contou 27.402 linhas de código, 25.090 de comentário e 4.067 em branco (densidade de comentários de 47,8%). Foram calculadas 35 métricas com valores. As distribuições são muito assimétricas:

| Métrica (classe) | Mediana | P90 | Máximo | Classe no máximo |
|---|---|---|---|---|
| LOC | 24 | 243 | 1406 | `ClassInfo` |
| WMC | 7 | 74 | 442 | `ClassInfo` |
| CBO | 3 | 13 | 45 | `ClassInfo` |
| RFC | 5 | 42 | 191 | `ClassInfo` |

Há 229 métodos acima de pelo menos uma heurística de complexidade. O maior é `LogicalZipFile.readCentralDirectory`, com 362 LOC e WMC 114.

**SpotBugs.** 373 ocorrências de 44 tipos (5 High, 213 Medium, 155 Low). Por grupo: estilo e boas práticas 205, segurança 81, correção e lógica 57, desempenho 30.

**PMD.** 185 ocorrências de 12 regras, todas de prioridade 3 ou 4. `EmptyCatchBlock` responde por 103. O CPD encontrou 5 duplicações de 45 a 102 linhas.

**Bad smells confirmados (8 tipos).** Large Class (`ClassInfo`), Long Method (`LogicalZipFile.readCentralDirectory`, `Classfile.readMethods`), Long Parameter List / Data Clumps (`GraphvizDotfileGenerator.labelClassNodeHTML`), Duplicated Code (consultas de anotação em 5 classes), Swallowed Exception (`catch` vazio de `Exception`/`Throwable`), Inconsistent Synchronization (conversão lazy em `AnnotationInfo`/`ClassInfo`), Mutable Global State (`ClassLoaderHandlerRegistry`, `ClassGraph.CIRCUMVENT_ENCAPSULATION`) e Exposed Internal Representation (`AnnotationInfo.getParameterValues`). Os maiores riscos de bug real são a sincronização inconsistente e o estado mutável exposto.

## Desvios do plano e limitações

- **HTML do SpotBugs:** o plugin grava o HTML em `target/reports/spotbugs.html`, não em `target/spotbugs.html` como o plano previa. O script copia o arquivo do local real.
- **HTML do PMD:** gerado em `target/reports/pmd.html` e copiado de lá.
- **CK tcc/lcc:** o CK 0.7.0 produziu só 0, −1 ou NaN. Os valores foram mantidos nos dados, mas excluídos da interpretação.
- **Figuras:** como não há matplotlib/pandas no ambiente, não foram geradas figuras. Os CSVs de `chart-data/` estão prontos para uso externo.
- **CK e cloc:** contam LOC com metodologias diferentes (por classe, incluindo aninhadas, e por arquivo). Os números não são misturados.
- **`bad-smells.csv`:** é curado manualmente depois da inspeção do código. É uma entrada do `gerar-resumos.py`, não uma saída.
