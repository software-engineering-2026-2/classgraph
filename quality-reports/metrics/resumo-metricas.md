# Resumo de métricas — ClassGraph 4.8.196

**Ferramentas utilizadas:** CK 0.7.0 (`metrics/raw/class.csv`, `metrics/raw/method.csv`) e cloc 2.11 (`metrics/raw/cloc-by-file.csv`). Estatísticas calculadas por `gerar-resumos.py` (Python 3.12.3).

- Classes analisadas pelo CK (inclui classes aninhadas, enums, interfaces e anônimas): **270**
- Métodos analisados pelo CK: **2121**
- Arquivos analisados pelo cloc: **141**

## Definições

| Métrica | Nível | Definição |
|---|---|---|
| loc | classe | Linhas de código (sem brancos e comentários), contadas pelo CK |
| wmc | classe | Weighted Methods per Class: soma da complexidade ciclomática dos métodos |
| cbo | classe | Coupling Between Objects: tipos distintos dos quais a classe depende |
| cboModified | classe | CBO contando dependências de entrada e de saída |
| fanin | classe | Quantidade de classes que referenciam a classe |
| fanout | classe | Quantidade de classes referenciadas pela classe |
| dit | classe | Depth of Inheritance Tree |
| noc | classe | Number of Children (subclasses diretas) |
| rfc | classe | Response For a Class: métodos distintos invocados |
| lcom | classe | Lack of Cohesion of Methods (versão original) |
| lcom* | classe | LCOM normalizado (Henderson-Sellers), 0 = coesa, 1 = sem coesão |
| tcc | classe | Tight Class Cohesion |
| lcc | classe | Loose Class Cohesion |
| nosi | classe | Number of Static Invocations |
| totalMethodsQty | classe | Total de métodos declarados |
| totalFieldsQty | classe | Total de atributos declarados |
| visibleMethodsQty | classe | Métodos não privados |
| maxNestedBlocksQty | classe | Profundidade máxima de blocos aninhados |
| method.loc | método | Linhas de código do método |
| method.wmc | método | Complexidade ciclomática do método |
| method.parametersQty | método | Quantidade de parâmetros |
| method.maxNestedBlocksQty | método | Profundidade máxima de aninhamento |
| derivada.methodsQty | classe | Agregado de method.csv por classe |
| derivada.methodsLocTotal | classe | Agregado de method.csv por classe |
| derivada.methodsLocMean | classe | Agregado de method.csv por classe |
| derivada.methodsLocMax | classe | Agregado de method.csv por classe |
| derivada.methodsWmcTotal | classe | Agregado de method.csv por classe |
| derivada.methodsWmcMean | classe | Agregado de method.csv por classe |
| derivada.methodsWmcMax | classe | Agregado de method.csv por classe |
| derivada.methodsMaxParameters | classe | Agregado de method.csv por classe |
| cloc.code | arquivo/projeto | Linhas de código |
| cloc.comment | arquivo/projeto | Linhas de comentário |
| cloc.blank | arquivo/projeto | Linhas em branco |
| cloc.total | arquivo/projeto | code + comment + blank |
| cloc.commentDensity | arquivo/projeto | comment / (code + comment) |

## Estatísticas descritivas

P90 pelo posto mais próximo (`ceil(0,90·n) − 1` sobre os valores ordenados). O CK grava NaN em tcc e lcc para classes sem pares de métodos comparáveis (97 de 270 aqui); essas linhas são excluídas da estatística, por isso `count` varia. Nesta execução, o CK 0.7.0 produziu apenas 0 ou -1 para tcc/lcc nas demais classes, valores degenerados que não devem ser interpretados como coesão; use lcom* como medida de coesão.

| Fonte | Métrica | count | média | mediana | mín | máx | P90 |
|---|---|---|---|---|---|---|---|
| CK class.csv | loc | 270 | 97.5074 | 24 | 2 | 1406 | 243 |
| CK class.csv | wmc | 270 | 28.4111 | 7 | 0 | 442 | 74 |
| CK class.csv | cbo | 270 | 5.1852 | 3 | 0 | 45 | 13 |
| CK class.csv | cboModified | 270 | 9.4889 | 5.5 | 0 | 90 | 24 |
| CK class.csv | fanin | 270 | 4.3037 | 1 | 0 | 73 | 12 |
| CK class.csv | fanout | 270 | 5.1852 | 3 | 0 | 45 | 13 |
| CK class.csv | dit | 270 | 1.4963 | 1 | 1 | 7 | 3 |
| CK class.csv | noc | 270 | 0.137 | 0 | 0 | 8 | 0 |
| CK class.csv | rfc | 270 | 14.9333 | 5 | 0 | 191 | 42 |
| CK class.csv | lcom | 270 | 84.4 | 0 | 0 | 13617 | 87 |
| CK class.csv | lcom* | 270 | 0.3309 | 0 | 0 | 1 | 0.9085 |
| CK class.csv | tcc | 173 | -0.0867 | 0 | -1 | 0 | 0 |
| CK class.csv | lcc | 173 | -0.0867 | 0 | -1 | 0 | 0 |
| CK class.csv | nosi | 270 | 4.9296 | 1 | 0 | 63 | 16 |
| CK class.csv | totalMethodsQty | 270 | 7.7704 | 4 | 0 | 170 | 18 |
| CK class.csv | totalFieldsQty | 270 | 2.8963 | 1 | 0 | 44 | 7 |
| CK class.csv | visibleMethodsQty | 270 | 6.9148 | 3 | 0 | 156 | 16 |
| CK class.csv | maxNestedBlocksQty | 270 | 1.8444 | 1 | 0 | 10 | 5 |
| CK method.csv | loc | 2121 | 11.2574 | 5 | 1 | 362 | 23 |
| CK method.csv | wmc | 2121 | 3.6167 | 1 | 1 | 114 | 7 |
| CK method.csv | parametersQty | 2121 | 1.1466 | 1 | 0 | 14 | 3 |
| CK method.csv | maxNestedBlocksQty | 2121 | 0.8859 | 0 | 0 | 10 | 3 |
| derivada | methodsQty | 270 | 7.8556 | 4 | 0 | 170 | 18 |
| derivada | methodsLocTotal | 261 | 91.4828 | 22 | 1 | 1334 | 222 |
| derivada | methodsLocMean | 261 | 9.5414 | 5.3333 | 1 | 108 | 20.6667 |
| derivada | methodsLocMax | 261 | 27.2261 | 10 | 1 | 362 | 66 |
| derivada | methodsWmcTotal | 261 | 29.3908 | 8 | 1 | 442 | 74 |
| derivada | methodsWmcMean | 261 | 3.1559 | 1.7619 | 1 | 29 | 7 |
| derivada | methodsWmcMax | 261 | 9.1686 | 3 | 1 | 114 | 26 |
| derivada | methodsMaxParameters | 261 | 2.6284 | 2 | 0 | 14 | 5 |
| cloc | code | 141 | 194.3404 | 132 | 4 | 1581 | 455 |
| cloc | comment | 141 | 177.9433 | 122 | 30 | 2126 | 315 |
| cloc | blank | 141 | 28.844 | 21 | 1 | 281 | 55 |
| cloc | total | 141 | 401.1277 | 274 | 37 | 3988 | 763 |
| cloc | commentDensity | 141 | 0.5267 | 0.5281 | 0.2176 | 0.8976 | 0.71 |

## Totais do projeto (cloc)

| code | comment | blank | total | densidade de comentários |
|---|---|---|---|---|
| 27402 | 25090 | 4067 | 56559 | 47.8% |

O CK conta LOC por classe (classes aninhadas são contadas também na externa), enquanto o cloc conta por arquivo; os números não devem ser somados ou comparados diretamente.

## Top 10 classes por LOC, WMC e CBO (CK)

### Ordenado por LOC

| Classe | loc | wmc | cbo | lcom* |
|---|---|---|---|---|
| io.github.classgraph.ClassInfo | 1406 | 442 | 45 | 0.979902 |
| io.github.classgraph.Classfile | 1352 | 401 | 39 | 0.86842126 |
| io.github.classgraph.ScanResult | 877 | 265 | 37 | 0.9 |
| nonapi.io.github.classgraph.fastzipfilereader.NestedJarHandler | 705 | 114 | 22 | 0.908467 |
| io.github.classgraph.ClassGraph | 647 | 153 | 25 | 0.87662345 |
| nonapi.io.github.classgraph.utils.FileUtils | 636 | 179 | 8 | 0.9171123 |
| io.github.classgraph.MethodInfo | 621 | 206 | 24 | 0.9238095 |
| io.github.classgraph.Scanner | 614 | 139 | 40 | 0.7928995 |
| nonapi.io.github.classgraph.fastzipfilereader.LogicalZipFile | 582 | 191 | 13 | 0.8571429 |
| io.github.classgraph.ObjectTypedValueWrapper | 493 | 175 | 23 | 0.4825175 |

### Ordenado por WMC

| Classe | loc | wmc | cbo | lcom* |
|---|---|---|---|---|
| io.github.classgraph.ClassInfo | 1406 | 442 | 45 | 0.979902 |
| io.github.classgraph.Classfile | 1352 | 401 | 39 | 0.86842126 |
| io.github.classgraph.ScanResult | 877 | 265 | 37 | 0.9 |
| io.github.classgraph.MethodInfo | 621 | 206 | 24 | 0.9238095 |
| nonapi.io.github.classgraph.fastzipfilereader.LogicalZipFile | 582 | 191 | 13 | 0.8571429 |
| nonapi.io.github.classgraph.utils.FileUtils | 636 | 179 | 8 | 0.9171123 |
| io.github.classgraph.ObjectTypedValueWrapper | 493 | 175 | 23 | 0.4825175 |
| nonapi.io.github.classgraph.json.JSONDeserializer | 465 | 166 | 12 | 0.0 |
| io.github.classgraph.ClassGraph | 647 | 153 | 25 | 0.87662345 |
| io.github.classgraph.GraphvizDotfileGenerator | 469 | 146 | 17 | 0.82 |

### Ordenado por CBO

| Classe | loc | wmc | cbo | lcom* |
|---|---|---|---|---|
| io.github.classgraph.ClassInfo | 1406 | 442 | 45 | 0.979902 |
| io.github.classgraph.Scanner | 614 | 139 | 40 | 0.7928995 |
| io.github.classgraph.Classfile | 1352 | 401 | 39 | 0.86842126 |
| io.github.classgraph.ScanResult | 877 | 265 | 37 | 0.9 |
| io.github.classgraph.ClassGraph | 647 | 153 | 25 | 0.87662345 |
| io.github.classgraph.MethodInfo | 621 | 206 | 24 | 0.9238095 |
| io.github.classgraph.ObjectTypedValueWrapper | 493 | 175 | 23 | 0.4825175 |
| nonapi.io.github.classgraph.fastzipfilereader.NestedJarHandler | 705 | 114 | 22 | 0.908467 |
| nonapi.io.github.classgraph.classloaderhandler.ClassLoaderHandlerRegistry | 31 | 1 | 21 | 1.0 |
| io.github.classgraph.ClasspathElementZip | 492 | 138 | 20 | 0.85294116 |

## Top 15 métodos por complexidade (CK)

229 métodos atendem a pelo menos uma heurística (LOC > 30, WMC > 10, parâmetros > 4, aninhamento > 3); lista completa em `chart-data/metodos-complexos.csv`.

| Classe | Método | Linha | LOC | WMC | Parâm. | Aninh. |
|---|---|---|---|---|---|---|
| LogicalZipFile | readCentralDirectory | 451 | 362 | 114 | 2 | 7 |
| JSONDeserializer | populateObjectFromJsonObject | 264 | 233 | 84 | 6 | 7 |
| ClasspathOrder | addClasspathEntry | 378 | 189 | 72 | 4 | 6 |
| JSONDeserializer | jsonBasicValueToObject | 71 | 145 | 64 | 3 | 3 |
| Classfile | readMethods | 1609 | 261 | 56 | 0 | 7 |
| ClasspathElementDir | scanPathRecursively | 459 | 145 | 52 | 2 | 5 |
| FileUtils | sanitizeEntryPath | 190 | 96 | 52 | 4 | 5 |
| GraphvizDotfileGenerator | labelClassNodeHTML | 323 | 176 | 51 | 8 | 8 |
| ClasspathFinder | ClasspathFinder | 143 | 122 | 50 | 4 | 5 |
| ClasspathElementZip | scanPaths | 587 | 111 | 49 | 1 | 6 |
| ClassGraphClassLoader | findClass | 141 | 123 | 48 | 1 | 5 |
| MethodInfo | toString | 995 | 136 | 46 | 2 | 4 |
| FastPathResolver | resolve | 479 | 74 | 42 | 3 | 2 |
| AnnotationInfo$AnnotationInvocationHandler | invoke | 350 | 134 | 40 | 3 | 5 |
| ObjectTypedValueWrapper | convertWrapperArraysToPrimitiveArrays | 372 | 115 | 40 | 2 | 4 |

## Interpretação

As distribuições são fortemente assimétricas: a mediana das métricas de tamanho e complexidade é baixa, mas o máximo fica dezenas de vezes acima do P90. Isso indica que a maior parte das classes é pequena e que a complexidade está concentrada em poucas classes centrais do scanner (`ClassInfo`, `Classfile`, `ClassGraph`, `Scanner`, `ScanResult`, `ClasspathFinder` e afins). Essas classes são os candidatos naturais a Large Class / God Class e foram verificadas manualmente em `bad-smells/relatorio-bad-smells.md`.

## Limitações

- O CK analisa código-fonte sem resolver todos os tipos; CBO/RFC podem subestimar dependências.
- Classes anônimas e aninhadas aparecem como linhas próprias no CK.
- tcc e lcc do CK 0.7.0 vieram degenerados (somente 0, -1 ou NaN); mantidos por rastreabilidade, mas excluídos da interpretação.
- Não há matplotlib/pandas no ambiente: nenhuma figura foi gerada; os CSVs em `chart-data/` estão prontos para gráficos externos.
