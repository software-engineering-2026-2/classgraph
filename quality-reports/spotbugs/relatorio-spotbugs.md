# Relatório SpotBugs — ClassGraph 4.8.196

**Data:** 2026-10-29 · **Autor:** Rafael Serey · **Commit:** `8f16afe2`
**Ferramenta utilizada:** SpotBugs 4.10.5 via `spotbugs-maven-plugin` 4.10.5.0, `effort=Max`, `threshold=Low`, sobre `target/classes` compilado com JDK 17.

Arquivos: [XML bruto](raw/spotbugsXml.xml) · [HTML do plugin](raw/spotbugs.html) · [CSV completo](achados.csv) · [log](raw/spotbugs.log)

## Síntese

O SpotBugs encontrou **373 ocorrências** de 44 tipos de bug: 5 High (prioridade 1), 213 Medium (prioridade 2) e 155 Low (prioridade 3).

| Grupo | Categorias SpotBugs | Ocorrências | High | Medium | Low |
|---|---|---|---|---|---|
| Estilo e boas práticas | STYLE, BAD_PRACTICE, I18N | 205 | 1 | 116 | 88 |
| Segurança | MALICIOUS_CODE, SECURITY | 81 | 3 | 72 | 6 |
| Desempenho | PERFORMANCE | 30 | 1 | 2 | 27 |
| Correção e lógica | CORRECTNESS, MT_CORRECTNESS | 57 | 0 | 23 | 34 |
| **Total** | | **373** | **5** | **213** | **155** |

Classes com mais ocorrências: `ClassInfo` (32), `ClasspathElementZip` (16), `NestedJarHandler` (14), `LogicalZipFile` (12), `ReflectionDriver` (12), `Scanner` (12), `Classfile` (11).

Regras mais frequentes: `EI_EXPOSE_REP` (64), `RV_RETURN_VALUE_IGNORED_INFERRED` (54), `IAOM_DO_NOT_INCREASE_METHOD_ACCESSIBILITY` (33), `CT_CONSTRUCTOR_THROW` (29), `SIC_INNER_SHOULD_BE_STATIC_ANON` (27), `THROWS_METHOD_THROWS_RUNTIMEEXCEPTION` (24), `THROWS_METHOD_THROWS_CLAUSE_BASIC_EXCEPTION` (20), `PA_PUBLIC_PRIMITIVE_ATTRIBUTE` (15), `IS2_INCONSISTENT_SYNC` (13).

## Tipos de bug

As seções abaixo agrupam os tipos por tema. A tabela da síntese usa a categoria oficial do SpotBugs: por exemplo, `NP_*` e `UC_USELESS_CONDITION` são STYLE, e `MS_SHOULD_BE_FINAL` é MALICIOUS_CODE. Por isso, a contagem de uma seção pode diferir da linha correspondente da tabela.

### Segurança

#### `MS_MUTABLE_ARRAY` — Field is a mutable array (High)
- **Descrição:** campo `public static final` do tipo array. `final` não impede que o conteúdo seja alterado.
- **Ocorrências:** 2, em `ClassLoaderHandlerRegistry.AUTOMATIC_LIB_DIR_PREFIXES` (`:91`) e `DEFAULT_PACKAGE_ROOT_PREFIXES` (`:139`).
- **Impacto:** qualquer código da JVM pode mudar os prefixos usados em todos os scans. Confirmado como bad smell S10.
- **Literatura:** *Effective Java*, 3ª ed., item 15 (minimizar acessibilidade; arrays públicos estáticos).

#### `EI_EXPOSE_REP` / `EI_EXPOSE_REP2` — May expose / store internal representation (Medium)
- **Descrição:** um getter devolve, ou o construtor armazena, a referência a um objeto mutável interno.
- **Ocorrências:** 64 + 4. Exemplos: `AnnotationInfo.getParameterValues` (`:161`, `:208`), `ArrayClassInfo.getElementClassInfo` (`:146`), `Resource.<init>` (`:86`).
- **Impacto:** na maioria dos casos o objeto devolvido é um nó do grafo de classes, compartilhado por design (falso positivo). Já as listas mutáveis devolvidas sem `makeUnmodifiable()` permitem corromper o `ScanResult` (S12).
- **Literatura:** *Effective Java*, item 50 (cópias defensivas).

#### `MC_OVERRIDABLE_METHOD_CALL_IN_CONSTRUCTOR` (Low), `DP_CREATE_CLASSLOADER_INSIDE_DO_PRIVILEGED` (Medium), `MS_EXPOSE_REP` (Medium)
- **Descrição:** chamada a método sobrescrevível no construtor (`ClassInfo.<init>:238`, `ArrayClassInfo.<init>:68`), criação de *classloader* fora de `doPrivileged` e exposição de estado estático.
- **Ocorrências:** 3, 2 e 1.
- **Impacto:** uma subclasse pode observar o objeto parcialmente construído. Com o `SecurityManager` removido nas JVMs atuais, o `doPrivileged` tem relevância baixa.
- **Literatura:** *Effective Java*, item 19 (construtores não devem invocar métodos sobrescrevíveis).

#### `USO_UNSAFE_STATIC_METHOD_SYNCHRONIZATION` (SECURITY, Medium) e `ENV_USE_PROPERTY_INSTEAD_OF_ENV` (BAD_PRACTICE, Medium)
- **Ocorrências:** 1 cada. O primeiro é o único achado da categoria SECURITY: `VersionFinder.getVersion` é `static synchronized`, e o lock (o objeto `Class`) pode ser obtido por código externo. O segundo é a leitura de uma variável de ambiente onde uma *system property* seria mais portável e controlável.
- **Impacto:** com um lock público, código de terceiros pode causar *deadlock* ou negação de serviço. O impacto do segundo é baixo.

### Correção e lógica

#### `IS2_INCONSISTENT_SYNC` — Inconsistent synchronization (Medium)
- **Descrição:** o campo é acessado ora com lock, ora sem.
- **Ocorrências:** 13. Exemplos: `ClassInfo.annotationDefaultParamValuesHasBeenConvertedToPrimitive` (acesso em `AnnotationInfo:150`), `ClassInfo.typeSignature` (`:3690`), `ClassInfo.typeDescriptor` (`:3488`), `MethodInfo` (`:841–866`), `ClasspathElement.classpathElementIdxWithinParent` (`:270`).
- **Impacto:** condição de corrida na inicialização lazy de valores consultados por várias threads. Confirmado como S09.
- **Literatura:** Goetz, *Java Concurrency in Practice*, caps. 2–3 (atomicidade e visibilidade).

#### `AT_STALE_THREAD_WRITE_OF_PRIMITIVE`, `AT_NONATOMIC_OPERATIONS_ON_SHARED_VARIABLE`, `AT_NONATOMIC_64BIT_PRIMITIVE` (Medium)
- **Descrição:** escrita de primitivo compartilhado sem garantia de visibilidade, ou operação composta (`modifiers |= …`) não atômica.
- **Ocorrências:** 8 + 2 + 1. Exemplos: `ClassInfo.setClassfileVersion` (`:450`), `ClassInfo.setNestedClassModifiers` (`:485`), `ClassInfo` (`:461`), `Slice` (`:236`).
- **Impacto:** em geral, ocorrem na fase de construção do grafo (o Javadoc de `ClassInfo.java:362` diz *not threadsafe*). O risco real é baixo, mas a regra não é explícita no código.
- **Literatura:** JLS §17.4 (modelo de memória); *JCIP*, cap. 3.

#### `IAOM_DO_NOT_INCREASE_METHOD_ACCESSIBILITY` (Low)
- **Ocorrências:** 33, como `AnnotationClassRef.loadClass` (`:106`, `:128`) e `getClassInfo` (`:165`).
- **Impacto:** a sobrescrita torna `public` um método `protected` da superclasse. É uma decisão de API deliberada, com impacto pequeno.

#### `NP_NULL_ON_SOME_PATH_FROM_RETURN_VALUE`, `NP_LOAD_OF_KNOWN_NULL_VALUE` (Medium), `BC_UNCONFIRMED_CAST` (Low)
- **Ocorrências:** 4 + 1 + 2. Exemplo: `ClasspathElementDir.scanPathRecursively` (`:605`), `Path.getFileName()` sem checagem de `null`.
- **Impacto:** possível `NullPointerException`. No caso analisado, o `Path` vem de uma listagem de diretório e nunca é a raiz (falso positivo).
- **Literatura:** Hoare, "Null References: The Billion Dollar Mistake"; *Effective Java*, item 55 (`Optional`).

#### `EQ_COMPARETO_USE_OBJECT_EQUALS`, `EQ_DOESNT_OVERRIDE_EQUALS` (Medium), `UC_USELESS_CONDITION`, `RCN_REDUNDANT_NULLCHECK_OF_NONNULL_VALUE` (Low)
- **Ocorrências:** 2 + 1 + 3 + 3. Exemplos: `Classfile.readFields:1532`, `Classfile.readMethods:1933`, `PackageInfo.getOrCreatePackage:341`.
- **Impacto:** `compareTo` inconsistente com `equals` quebra coleções ordenadas. As condições redundantes indicam código morto ou uma suposição errada.
- **Literatura:** *Effective Java*, itens 10, 11 e 14.

### Desempenho

#### `SIC_INNER_SHOULD_BE_STATIC_ANON` (Low)
- **Ocorrências:** 27, como `ClassGraph$3` (`scanAsync:1692`), `ClassInfo$2` (`getSubinterfaces:2064`) e `ClassInfo$4` (`:3112`).
- **Impacto:** cada classe anônima guarda uma referência implícita ao objeto externo. Isso pode reter o `ScanResult` por mais tempo do que o necessário (vazamento de memória).
- **Literatura:** *Effective Java*, item 24 (preferir classes membro estáticas).

#### `DM_GC` (High), `SBSC_USE_STRINGBUFFER_CONCATENATION` (Medium), `URF_UNREAD_FIELD` (Medium)
- **Ocorrências:** 1 cada. Exemplo: `FileUtils.freeUnreachableBuffers` (`:1122`), que chama `System.gc()`.
- **Impacto:** a chamada é intencional e documentada, para liberar buffers mapeados antes de apagar arquivos (falso positivo). A concatenação em laço é custo quadrático localizado.

### Estilo e boas práticas

#### `RV_RETURN_VALUE_IGNORED_INFERRED` (Medium)
- **Ocorrências:** 54, como `ClassGraph.acceptOrRejectLibOrExtJars` (`:1201`) e `ClassInfo.findReferencedClassInfo` (`:3792`).
- **Impacto:** quase sempre o valor ignorado é o `LogNode` devolvido por `log(...)` (API fluente). É um falso positivo.

#### `CT_CONSTRUCTOR_THROW` (Medium)
- **Ocorrências:** 29, como `ArrayTypeSignature.<init>:74`, `BaseTypeSignature.<init>:67` e `AnnotationInfo$AnnotationInvocationHandler.<init>:339`.
- **Impacto:** um construtor que lança exceção deixa a classe vulnerável a *finalizer attacks* se ela não for `final`. O impacto é baixo, mas fácil de mitigar com `final` ou com uma *factory*.
- **Literatura:** SEI CERT OBJ11-J.

#### `THROWS_METHOD_THROWS_RUNTIMEEXCEPTION`, `THROWS_METHOD_THROWS_CLAUSE_BASIC_EXCEPTION`, `THROWS_METHOD_THROWS_CLAUSE_THROWABLE` (Low)
- **Ocorrências:** 24 + 20 + 2, como `LogicalZipFile.getManifestValue:239`, `AutoCloseableExecutorService.close:129` e `NarcissusReflectionDriver.findClass:121`.
- **Impacto:** cláusulas `throws Exception`/`Throwable` genéricas obrigam o chamador a tratar tudo de forma genérica.
- **Literatura:** *Effective Java*, item 73 (lançar exceções apropriadas à abstração); *Clean Code*, cap. 7.

#### `PA_PUBLIC_PRIMITIVE_ATTRIBUTE` (Medium), `PA_PUBLIC_MUTABLE_OBJECT_ATTRIBUTE` (Low)
- **Ocorrências:** 15 + 3, concentradas em `LogicalZipFile` (`:314–340`) e `NestedJarHandler` (`:169`, `:400`).
- **Impacto:** atributos públicos mutáveis quebram o encapsulamento das classes internas do leitor zip.
- **Literatura:** *Effective Java*, item 16.

#### `DE_MIGHT_IGNORE`, `REC_CATCH_EXCEPTION` (Low/Medium)
- **Ocorrências:** 9 + 5, como `ClassInfo.toString:3945`, `CloseableByteBuffer.close:75` e `VersionFinder.getVersion:255`.
- **Impacto:** exceções descartadas ou capturadas de forma ampla demais, a mesma causa raiz dos `EmptyCatchBlock` do PMD (S07, S08).

#### `DMI_HARDCODED_ABSOLUTE_FILENAME` (Medium), `BIT_SIGNED_CHECK` (Low), `MS_SHOULD_BE_FINAL` (High), `DM_DEFAULT_ENCODING` (High)
- **Ocorrências:** 9 em `SystemJarFinder.<clinit>` (`:218+`), com caminhos padrão de JREs. 9 em `ClasspathElementZip.getPosixFilePermissions` (`:395+`). 1 em `ClassGraph.CIRCUMVENT_ENCAPSULATION` (`:135`). 1 em `ClassInfoList.generateGraphVizDotFile` (`:852`), `new PrintWriter(File)`.
- **Impacto:** os caminhos fixos são intencionais. O campo estático mutável é um estado global (S11). `PrintWriter(File)` usa a codificação padrão da plataforma e pode gerar arquivos `.dot` diferentes no Windows.
- **Literatura:** *Effective Java*, item 17; JEP 400 (UTF-8 por padrão no JDK 18).

## Impacto Geral

- **Manutenibilidade:** 205 dos 373 achados (55%) são de estilo e boas práticas. Isoladamente, cada um é de baixo risco. Juntos, mostram cláusulas `throws` genéricas, exceções ignoradas e classes anônimas não estáticas espalhadas pelo código.
- **Segurança:** os 81 achados de segurança vêm quase todos de exposição de representação interna. Os dois `MS_MUTABLE_ARRAY` e as listas mutáveis devolvidas permitem que código de terceiros na mesma JVM altere o comportamento da biblioteca.
- **Desempenho:** o impacto é baixo. O ponto relevante são as 27 classes anônimas que podem reter o `ScanResult` e atrasar a coleta de lixo.
- **Confiabilidade:** os 24 achados de `MT_CORRECTNESS` são os mais sérios. A inicialização lazy sem sincronização consistente (S09) pode produzir resultados incorretos sob concorrência, e esse tipo de falha é difícil de reproduzir.

## Recomendações de Correção

1. Tornar privados os arrays de `ClassLoaderHandlerRegistry` e expô-los como `List` imutável.
2. Unificar a conversão lazy de valores de anotação num único método `synchronized` de `ClassInfo`. Rever os outros 12 `IS2_INCONSISTENT_SYNC` com o mesmo critério.
3. Chamar `makeUnmodifiable()` nas listas devolvidas por getters públicos (`AnnotationInfo.getParameterValues`).
4. Trocar `new PrintWriter(File)` por `new PrintWriter(file, "UTF-8")`.
5. Transformar as classes anônimas de `ClassInfo`/`ClassGraph` em classes estáticas ou lambdas sem captura.
6. Restringir as cláusulas `throws Exception`/`Throwable` às exceções reais.
7. Adicionar ao build um filtro de exclusão (`spotbugs-exclude.xml`) com os falsos positivos justificados (`RV_RETURN_VALUE_IGNORED_INFERRED` sobre `LogNode`, `DM_GC`, `DMI_HARDCODED_ABSOLUTE_FILENAME`), para que os achados novos se destaquem.

## Conclusão

O ClassGraph não tem achados de correção graves no nível High: os 5 de prioridade 1 são dois arrays mutáveis, um campo estático não final, uma dependência de codificação padrão e um `System.gc()` intencional. O volume total (373) vem principalmente de regras de estilo e de `EI_EXPOSE_REP`, que, numa biblioteca de grafo de objetos, gera muitos falsos positivos. Os pontos que merecem ação são a sincronização inconsistente no modelo de anotações e o estado mutável exposto, que podem causar falhas em aplicações concorrentes.
