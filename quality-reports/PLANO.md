# Plano da análise de qualidade — ClassGraph 4.8.196

Plano para coletar métricas, rodar SpotBugs e PMD e identificar bad smells no ClassGraph, sem alterar `src/` nem `pom.xml`. Toda a saída fica em `quality-reports/`. Reprodução, depois de implementado:

```bash
bash quality-reports/comandos.sh
```

Registrado em 2026-10-29.

## Estado verificado (somente leitura)

- Branch `main`, working tree limpo.
- Commit `8f16afe2` (`8f16afe2a8483bd8e5f020da31e9b870fb267f4c`), versão 4.8.196.
- Código: 141 arquivos Java em `src/main/java`.
- JDK 17 disponível em `/tmp/opencode/jdk17` (17.0.21 Temurin).
- Maven Wrapper 3.9.16 funcional com JDK 17.
- cloc 2.11 disponível em `/tmp/opencode/cloc`.
- CK 0.7.0 ainda não baixado, mas a URL responde HTTP 200.
- PMD 3.28.0 e SpotBugs 4.10.4.0 já existem no `~/.m2`; 4.10.5.0 será baixado.
- Python 3.12.3 disponível; matplotlib, pandas e numpy indisponíveis.
- `/target/` é ignorado pelo Git; será removido ao final para deixar apenas `quality-reports/`.

## 1. Preparação e rastreabilidade

1. Criar `quality-reports/` com a estrutura descrita neste plano.
2. Registrar no `README.md`: commit completo/curto, branch, versão, JDK, Maven, CK, cloc, SpotBugs, PMD, Python e comandos.
3. Criar `comandos.sh` reproduzível com:
   - `JAVA_HOME` apontando para JDK 17;
   - download do CK para `/tmp/opencode`;
   - uso do cloc local ou do PATH;
   - compilação, SpotBugs, PMD, cópia de artefatos e execução do Python;
   - verificação final de `git status` e `git diff -- src pom.xml`.
4. Salvar logs de execução em `*/raw/*.log` para rastreabilidade.

## 2. Métricas com CK e cloc

```bash
export JAVA_HOME=/tmp/opencode/jdk17
export PATH="$JAVA_HOME/bin:$PATH"

curl -fL -o /tmp/opencode/ck-0.7.0.jar \
  https://repo1.maven.org/maven2/com/github/mauricioaniche/ck/0.7.0/ck-0.7.0-jar-with-dependencies.jar

java -jar /tmp/opencode/ck-0.7.0.jar \
  src/main/java false 0 false quality-reports/metrics/raw/

/tmp/opencode/cloc --csv --by-file src/main/java \
  > quality-reports/metrics/raw/cloc-by-file.csv
```

Métricas documentadas:

- 18 métricas de classe do CK: loc, wmc, cbo, cboModified, fanin, fanout, dit, noc, rfc, lcom, lcom*, tcc, lcc, nosi, totalMethodsQty, totalFieldsQty, visibleMethodsQty, maxNestedBlocksQty.
- 4 métricas de método: loc, wmc, parametersQty, maxNestedBlocksQty.
- Métricas derivadas por classe: quantidade de métodos, LOC total/médio/máximo de métodos, WMC total/médio/máximo de métodos e máximo de parâmetros.
- Métricas do cloc: linhas de código, comentário, brancas, total e densidade de comentários por arquivo e totais do projeto.

`metricas-por-classe.csv` terá as métricas CK de classe mais as derivadas, ordenado por classe. As métricas do cloc ficam no resumo e em arquivo bruto próprio, porque são por arquivo e um arquivo pode conter várias classes.

## 3. SpotBugs e PMD sem alterar o `pom.xml`

```bash
./mvnw -B -DskipTests compile

./mvnw -B com.github.spotbugs:spotbugs-maven-plugin:4.10.5.0:spotbugs \
  -Dspotbugs.effort=Max \
  -Dspotbugs.threshold=Low \
  -Dspotbugs.xmlOutput=true \
  -Dspotbugs.htmlOutput=true \
  -Dspotbugs.failOnError=false

cp target/spotbugsXml.xml quality-reports/spotbugs/raw/
cp target/spotbugs.html quality-reports/spotbugs/raw/
```

Se o HTML não for gerado junto com o XML, haverá uma segunda execução apenas para HTML, preservando o XML já copiado. O mesmo vale para o PMD:

```bash
./mvnw -B org.apache.maven.plugins:maven-pmd-plugin:3.28.0:pmd \
  -Dformat=xml \
  -DlinkXRef=false \
  -DminimumPriority=5
```

Depois, uma execução com `-Dformat=html` para gerar `target/pmd.html`, se necessário, e cópia de ambos para `quality-reports/pmd/raw/`.

CPD é opcional. Se executado com sucesso, o resultado é salvo em `pmd/raw/cpd.xml` e usado apenas como evidência adicional, sem alterar os critérios de aceite.

## 4. Script `gerar-resumos.py`

Implementado apenas com a biblioteca padrão:

- Ler `class.csv`, `method.csv` e `cloc-by-file.csv` com tratamento de BOM, colunas ausentes e linha SUM.
- Ordenar classes, métodos e métricas para saída reproduzível.
- Calcular para cada métrica: contagem, média, mediana, mínimo, máximo e P90.
- P90 por posto mais próximo: ordenar os valores e usar `ceil(0.90 * n) - 1`; essa escolha fica documentada.
- Gerar:
  - `metrics/metricas-por-classe.csv`;
  - `metrics/resumo-metricas.md`;
  - `spotbugs/achados.csv`;
  - `pmd/achados.csv`;
  - `chart-data/metricas-resumo.csv`;
  - `chart-data/top-classes-loc-wmc-cbo.csv`;
  - `chart-data/metodos-complexos.csv`;
  - `chart-data/achados-por-ferramenta-categoria-severidade.csv`;
  - `chart-data/smells-por-tipo-severidade.csv`, quando `bad-smells.csv` existir.
- Se um XML/CSV não existir, gerar cabeçalhos vazios e registrar "não disponível", sem inventar valores.
- Imprimir contagem final de métricas, classes, métodos, achados e smells.

Mapeamento de severidade:

- SpotBugs: prioridade 1 = High, 2 = Medium, 3 = Low.
- PMD: prioridade 1 = High, 2 = Medium, 3 = Medium, 4 = Low, 5 = Info.

`top-classes-loc-wmc-cbo.csv` contém a união deduplicada das top 10 classes por LOC, WMC e CBO. `metodos-complexos.csv` contém os métodos que atendem a qualquer heurística: LOC > 30, WMC > 10, parâmetros > 4 ou blocos aninhados > 3.

## 5. Seleção e confirmação dos bad smells

Fluxo:

1. Extrair candidatos dos rankings CK: loc, wmc, cbo, fanout, lcom*, totalMethodsQty, totalFieldsQty por classe; loc, wmc, parametersQty, maxNestedBlocksQty por método.
2. Agrupar SpotBugs por classe e prioridade, e PMD por classe, regra e prioridade.
3. Abrir cada candidato em arquivo:linha e confirmar manualmente.
4. Descartar falsos positivos e registrar o motivo.
5. Selecionar no mínimo 5 tipos distintos; meta de 6 a 7.

Candidatos prováveis a validar, ainda não tratados como achados:

- `ClassInfo` como Large Class/God Class.
- Métodos muito longos em `Classfile`, `ClassInfo` ou `ClassGraph`.
- Construtores/métodos com muitos parâmetros.
- Classes com lcom* alto.
- Classes com CBO alto.
- Métodos com WMC/nested blocks altos.
- Achados SpotBugs do tipo `EI_EXPOSE_REP`/`EI_EXPOSE_REP2`, se confirmados no código.
- Duplicação detectada por CPD, se a execução opcional funcionar.

Cada smell terá:

- arquivo:linha do código real;
- trecho curto de código;
- ferramenta e regra/métrica de origem;
- ocorrências e tamanho afetado;
- LOC, WMC, CBO, LCOM* com a fonte de cada número;
- impacto na manutenibilidade e risco de bug;
- refatoração sugerida;
- justificativa dos falsos positivos considerados.

O CSV segue exatamente este cabeçalho:

```text
id,smell,class,file,line,severity,occurrences,loc,wmc,cbo,lcom_star,evidence_tool,evidence_rule,impact,refactoring
```

Para smells de método, `loc` e `wmc` são do método; `cbo` e `lcom_star` são da classe. Essa distinção fica documentada no relatório e no `chart-data/README.md`.

## 6. Relatórios e dados para gráficos

- `README.md`: índice, escopo, commit, ferramentas/versões, comandos, links e resumo dos achados.
- `metrics/resumo-metricas.md`: definições, tabela-resumo, top classes/métodos, interpretação e limitações.
- `spotbugs/relatorio-spotbugs.md`: totais por severidade/categoria, regras mais frequentes, classes mais afetadas, links e tabela de achados.
- `pmd/relatorio-pmd.md`: totais por severidade/regra, arquivos mais afetados, links e tabela de achados.
- `bad-smells/relatorio-bad-smells.md`: análise detalhada dos smells confirmados.
- `chart-data/README.md`: sugestões de barras, histogramas, dispersões e barras empilhadas.
- CSVs tidy em `chart-data/` conforme especificado.

Como não há matplotlib/pandas, não serão geradas figuras; isso fica registrado como limitação. Os CSVs ficam prontos para geração externa.

### Formato dos relatórios escritos

- **`bad-smells/relatorio-bad-smells.md`:** seção "Bad Smells" com cada smell numerado, título no formato "Nome do smell: código – ferramenta" e um parágrafo explicando o que o código faz, qual princípio ou boa prática é violado e a consequência (memória, concorrência, NullPointerException, manutenção). Em seguida, uma seção "Análise das Bad Smells" em prosa, ligando os smells a princípios de design (SOLID, padrões de projeto) e aos impactos em manutenção, extensibilidade, desempenho e confiabilidade.
- **`spotbugs/relatorio-spotbugs.md`:** título, data e autor; síntese com o total de ocorrências e uma tabela de ocorrências por grupo (estilo e boas práticas, segurança, desempenho, correção e lógica); para cada tipo de bug, os campos Descrição, Ocorrências (com exemplos de classe/método), Impacto e Literatura (Fowler, Clean Code, Effective Java etc.); depois Impacto Geral (manutenibilidade, segurança, desempenho, confiabilidade), Recomendações de Correção e Conclusão.
- **`pmd/relatorio-pmd.md`:** título, data e autor; "Análise das Métricas" com cada regra relevante numerada, sua categoria do PMD (Best Practices, Error Prone etc.), o problema e a correção recomendada; depois "Análise dos resultados" com o total de ocorrências e os problemas agrupados em legibilidade/manutenção, eficiência/desempenho e falhas críticas em tempo de execução.

## 7. Verificação final

```bash
find quality-reports -type f | sort
python3 - <<'PY'
# validar contagens, cabeçalhos CSV, XML e existência dos links
PY
git status --porcelain --untracked-files=all
git diff --exit-code -- src pom.xml
git log -1 --oneline
```

Critérios verificados:

- `quality-reports/` completo.
- Pelo menos 15 métricas com valores e fonte.
- Pelo menos 5 tipos distintos de bad smell com arquivo:linha, evidência e métrica.
- Nenhum valor inventado; ausências marcadas como "não disponível".
- `src/` e `pom.xml` sem alterações.
- Nenhum commit ou push.
- Apenas `quality-reports/` como adição visível no Git; `target/` removido após a cópia dos artefatos.

## Riscos e mitigações

| Risco | Mitigação |
|---|---|
| CK 0.7.0 não baixar | Registrar bloqueio, tentar novamente e continuar com cloc/SpotBugs/PMD |
| Compilação falhar com `-Werror` | Registrar erro exato; tentar apenas as etapas que não exigem `target/classes` |
| SpotBugs/PMD não baixarem | Usar versões locais disponíveis, registrando a substituição; se impossível, marcar "não disponível" |
| HTML não gerado pelo plugin | Segunda execução com `format=html`; se ainda falhar, manter XML e registrar |
| PMD gerar volume muito alto | Relatório com totais completos e tabela limitada, apontando para o CSV completo |
| CK e cloc discordarem de LOC | Explicar diferenças de metodologia e não misturar as fontes |
