# Dados para gráficos

**Ferramentas utilizadas:** CK 0.7.0, cloc 2.11, SpotBugs 4.10.5, PMD 7.17.0 e CPD 7.17.0 (dados de origem); `gerar-resumos.py` (Python 3.12.3) para gerar os CSVs. A coluna *Fonte* da tabela indica a ferramenta de cada arquivo.

CSVs *tidy* (uma observação por linha) gerados por `../gerar-resumos.py` a partir das saídas brutas. Não foram geradas figuras, porque o ambiente não tem matplotlib/pandas. Os arquivos podem ser abertos em planilha, R/ggplot2, Vega-Lite, Observable ou matplotlib em outra máquina.

| Arquivo | Linhas | Conteúdo | Fonte |
|---|---|---|---|
| `metricas-resumo.csv` | 35 | count, média, mediana, mín, máx e P90 de cada métrica (CK classe, CK método, derivadas, cloc) | CK, cloc |
| `top-classes-loc-wmc-cbo.csv` | 14 | União deduplicada das top 10 classes por LOC, WMC e CBO; `top_by` informa em qual ranking e posição cada classe entrou | CK `class.csv` |
| `metodos-complexos.csv` | 229 | Métodos com LOC > 30, WMC > 10, parâmetros > 4 ou aninhamento > 3; `criteria` lista as heurísticas atendidas | CK `method.csv` |
| `achados-por-ferramenta-categoria-severidade.csv` | 20 | Contagem por ferramenta × categoria × severidade | SpotBugs XML, PMD XML |
| `smells-por-tipo-severidade.csv` | 8 | Instâncias confirmadas e ocorrências da regra de origem por tipo de smell × severidade | `../bad-smells/bad-smells.csv` |

P90 usa o posto mais próximo: os valores são ordenados e o índice é `ceil(0,90 · n) − 1`.

## Convenções

- **Severidade.** SpotBugs: prioridade 1 = High, 2 = Medium, 3 = Low. PMD: prioridade 1 = High, 2–3 = Medium, 4 = Low, 5 = Info.
- **`bad-smells.csv`.** Para smells de método (Long Method, Long Parameter List, Swallowed Exception, Inconsistent Synchronization, Exposed Internal Representation), `loc` e `wmc` são do **método** e `cbo` e `lcom_star` são da **classe**. Para Large Class e Mutable Global State, todos os valores são da classe. Para Duplicated Code, `loc` é o tamanho do maior bloco duplicado (CPD) e `wmc`/`cbo`/`lcom_star` são da primeira classe listada.
- **`occurrences`** em `bad-smells.csv` é o número de ocorrências da regra de origem no projeto (por exemplo, 103 `EmptyCatchBlock`), não o número de instâncias confirmadas. `instances` em `smells-por-tipo-severidade.csv` conta as instâncias confirmadas manualmente.
- Os valores de tcc/lcc do CK 0.7.0 vieram degenerados (0, −1 ou NaN) e não devem ser plotados como coesão.

## Sugestões de gráficos

1. **Barras horizontais:** `top-classes-loc-wmc-cbo.csv`, classe × LOC, ordenado, com cor por `top_by`. Mostra a concentração em `ClassInfo`, `Classfile` e `ScanResult`.
2. **Histograma (escala log no eixo x):** LOC e WMC de `../metrics/metricas-por-classe.csv`. A assimetria (mediana 24, P90 243, máximo 1406) fica evidente.
3. **Dispersão:** WMC × CBO por classe, com tamanho do ponto = LOC. Classes no quadrante superior direito são candidatas a God Class.
4. **Dispersão de métodos:** `metodos-complexos.csv`, LOC × WMC, com cor por `maxNestedBlocksQty`. Destaca `readCentralDirectory` e `populateObjectFromJsonObject`.
5. **Barras empilhadas:** `achados-por-ferramenta-categoria-severidade.csv`, categoria no eixo x, contagem no eixo y, empilhado por severidade, com uma faceta por ferramenta.
6. **Barras agrupadas:** `smells-por-tipo-severidade.csv`, tipo de smell × instâncias, com cor por severidade.
7. **Box plot:** `metricas-resumo.csv` permite montar um *box plot* aproximado (mín, mediana, P90, máx) para cada métrica de classe.
