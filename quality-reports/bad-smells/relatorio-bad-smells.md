# Relatório de Bad Smells — ClassGraph 4.8.196

**Data:** 2026-10-29 · **Autor:** Rafael Serey · **Commit:** `8f16afe2`
**Ferramentas utilizadas:** CK 0.7.0 (métricas de classe e método), SpotBugs 4.10.5 via `spotbugs-maven-plugin` 4.10.5.0, PMD 7.17.0 e CPD 7.17.0 via `maven-pmd-plugin` 3.28.0, e inspeção manual do código-fonte. Cada smell indica no título a ferramenta que o detectou.

Os smells abaixo foram selecionados a partir dos rankings do CK (`metrics/metricas-por-classe.csv`, `chart-data/metodos-complexos.csv`), dos achados do SpotBugs (`spotbugs/achados.csv`), do PMD (`pmd/achados.csv`) e do CPD (`pmd/raw/cpd.xml`). Cada candidato foi aberto no código e confirmado manualmente; os descartados estão em [Falsos positivos considerados](#falsos-positivos-considerados). Dados tabulares: [`bad-smells.csv`](bad-smells.csv).

Resultado: **12 ocorrências confirmadas de 8 tipos distintos**.

Convenção dos números: para smells de método, LOC e WMC são do **método** (CK `method.csv`) e CBO e LCOM\* são da **classe** (CK `class.csv`). Para Duplicated Code, LOC é o tamanho do bloco duplicado (CPD). Linhas referem-se ao código-fonte do commit analisado.

| # | Smell | Local | Ferramenta / regra | LOC | WMC | CBO | LCOM\* |
|---|---|---|---|---|---|---|---|
| S01 | Large Class (God Class) | `ClassInfo.java:67` | CK | 1406 (classe) | 442 | 45 | 0,98 |
| S02 | Long Method | `LogicalZipFile.java:450` | CK | 362 | 114 | 13 | 0,86 |
| S03 | Long Method | `Classfile.java:1609` | CK | 261 | 56 | 39 | 0,87 |
| S04 | Long Parameter List / Data Clumps | `GraphvizDotfileGenerator.java:321` | CK `parametersQty=8` | 176 | 51 | 17 | 0,82 |
| S05 | Duplicated Code | `ClassInfo.java:2223` ↔ `ClassMemberInfo.java:299` ↔ `MethodParameterInfo.java:181` | CPD | 80–102 | — | — | — |
| S06 | Duplicated Code | `ModuleInfo.java:258` ↔ `PackageInfo.java:137` | CPD | 67 | — | — | — |
| S07 | Swallowed Exception | `ClassInfo.java:3461` | PMD `EmptyCatchBlock` | 12 | 3 | 45 | 0,98 |
| S08 | Swallowed Exception | `ReflectionDriver.java:505` | PMD `EmptyCatchBlock` | 17 | 5 | 4 | 0,95 |
| S09 | Inconsistent Synchronization | `AnnotationInfo.java:150` | SpotBugs `IS2_INCONSISTENT_SYNC` | 59 | 26 | 11 | 0,78 |
| S10 | Mutable Global State | `ClassLoaderHandlerRegistry.java:91,139` | SpotBugs `MS_MUTABLE_ARRAY` | 31 (classe) | 1 | 21 | 1,00 |
| S11 | Mutable Global State | `ClassGraph.java:135` | SpotBugs `MS_SHOULD_BE_FINAL` | 647 (classe) | 153 | 25 | 0,88 |
| S12 | Exposed Internal Representation | `AnnotationInfo.java:161` | SpotBugs `EI_EXPOSE_REP` | 59 | 26 | 11 | 0,78 |

## Bad Smells

### 1. Large Class (God Class): `io.github.classgraph.ClassInfo` – CK

```java
// src/main/java/io/github/classgraph/ClassInfo.java:67
public class ClassInfo extends ScanResultObject implements Comparable<ClassInfo>, HasName {
```

`ClassInfo` representa uma classe escaneada, mas também guarda e navega a hierarquia (superclasses, subclasses, interfaces, classes aninhadas), resolve anotações diretas, herdadas e meta-anotações, mantém listas de campos e métodos, analisa a assinatura genérica, decora type annotations, gera o `toString` e participa da serialização JSON. O CK mede 1406 LOC, WMC 442, CBO 45 (máximo do projeto), 170 métodos, 36 atributos e LCOM\* 0,98: os métodos quase não compartilham atributos, o que indica várias responsabilidades independentes na mesma classe. Isso viola o Princípio da Responsabilidade Única. Na prática, qualquer mudança no modelo (uma nova consulta de anotação ou um ajuste de assinatura) passa por um arquivo de quase 4000 linhas físicas (3988), que é também o que tem mais achados no SpotBugs (32). O acoplamento com 45 tipos faz uma alteração local afetar partes distantes.

### 2. Long Method: `LogicalZipFile.readCentralDirectory` – CK

```java
// src/main/java/nonapi/io/github/classgraph/fastzipfilereader/LogicalZipFile.java:450
private void readCentralDirectory(final NestedJarHandler nestedJarHandler, final LogNode log)
        throws IOException, InterruptedException {
    if (slice.sliceLength < 22) {
        throw new IOException("Zipfile too short to have a central directory");
    }
```

O método localiza o registro EOCD (com fallback), interpreta Zip64, lê todas as entradas do diretório central, trata prefixos de jars aninhados, entradas multi-release e o manifest. Tudo isso fica em 362 LOC (CK), com complexidade ciclomática 114 e 7 níveis de aninhamento; no fonte, o método vai da linha 450 à 990. Ele viola a regra de que cada método deve fazer uma só coisa num único nível de abstração (Clean Code, cap. 3). Como o código interpreta bytes que não são confiáveis, cada correção de parsing (como a da busca do EOCD, documentada nos comentários) precisa ser feita num bloco que mistura todas as etapas. Isso aumenta o risco de regressão e impede testar unitariamente uma etapa isolada.

### 3. Long Method: `Classfile.readMethods` – CK

```java
// src/main/java/io/github/classgraph/Classfile.java:1609
private void readMethods() throws IOException, ClassfileFormatException {
```

Lê a tabela de métodos do classfile e, dentro do laço, cada atributo de método (`Signature`, `Exceptions`, `MethodParameters`, `RuntimeVisible*Annotations`, type annotations, `AnnotationDefault`, `Code`). São 261 LOC, WMC 56 e 7 níveis de aninhamento. A classe `Classfile` já tem WMC 401 e CBO 39. Como em S02, o método mistura iteração, despacho por nome de atributo e decodificação. Para suportar um novo atributo da JVMS, é preciso editar o meio de um `if/else` aninhado, quando bastaria adicionar um leitor, o que viola o Princípio Aberto/Fechado.

### 4. Long Parameter List / Data Clumps: `GraphvizDotfileGenerator.labelClassNodeHTML` – CK

```java
// src/main/java/io/github/classgraph/GraphvizDotfileGenerator.java:321
private static void labelClassNodeHTML(final ClassInfo ci, final String shape, final String boxBgColor,
        final boolean showFields, final boolean showMethods, final boolean useSimpleNames,
        final ScanSpec scanSpec, final StringBuilder buf) {
```

O método tem 8 parâmetros (CK `parametersQty=8`, o maior do projeto), 176 LOC e WMC 51. As três chamadas (linhas 612, 619 e 626) repetem o mesmo grupo `showFields, showMethods, useSimpleNames, scanSpec, buf`, o que é um *Data Clump* (Fowler). São três `boolean` posicionais seguidos: trocar `showFields` por `showMethods` compila sem erro e muda a saída sem aviso. A lista longa também indica que essas opções deveriam ser estado de um objeto de renderização.

### 5. Duplicated Code: consultas de anotação em `ClassInfo`, `ClassMemberInfo` e `MethodParameterInfo` – PMD CPD

```java
// src/main/java/io/github/classgraph/ModuleInfo.java (mesmo padrão nas 5 classes)
public AnnotationInfo getAnnotationInfo(final Class<? extends Annotation> annotation) {
    Assert.isAnnotation(annotation);
    return getAnnotationInfo(annotation.getName());
}
public boolean hasAnnotation(final Class<? extends Annotation> annotation) {
    Assert.isAnnotation(annotation);
    return hasAnnotation(annotation.getName());
}
```

O CPD encontrou três duplicações de 80 a 102 linhas (101 a 149 tokens) entre `ClassInfo.java:2223–2324`, `ClassMemberInfo.java:299–380` e `MethodParameterInfo.java:181–260`. É a família `getAnnotationInfo(Class|String)`, `getAnnotationInfoRepeatable(...)` e `hasAnnotation(...)`, com o Javadoc quase idêntico, copiada em cada tipo anotável. Isso viola o princípio DRY. Uma correção de semântica, por exemplo no tratamento de `@Repeatable`, precisa ser replicada à mão, e as cópias já começaram a divergir nos comentários ("on this class" / "on this method").

### 6. Duplicated Code: `ModuleInfo` e `PackageInfo` – PMD CPD

O CPD encontrou 67 linhas e 145 tokens idênticos entre `ModuleInfo.java:258–324` e `PackageInfo.java:137–203`: a montagem lazy de `AnnotationInfoList` a partir de `annotationInfoSet` e as mesmas quatro consultas de anotação. É o mesmo problema de S05 em outra hierarquia. Junto com S05, são cinco classes que implementam o mesmo contrato sem uma abstração comum.

### 7. Swallowed Exception: `ClassInfo.getTypeSignatureOrTypeDescriptor` – PMD

```java
// src/main/java/io/github/classgraph/ClassInfo.java:3454
public ClassTypeSignature getTypeSignatureOrTypeDescriptor() {
    ClassTypeSignature typeSig = null;
    try {
        typeSig = getTypeSignature();
        if (typeSig != null) { return typeSig; }
    } catch (final Exception e) {
        // Ignore
    }
    return getTypeDescriptor();
}
```

A intenção, cair no descriptor quando a assinatura genérica está corrompida, é válida. Mas `catch (Exception)` com corpo vazio também engole `NullPointerException`, `ClassCastException` e qualquer outro defeito de programação dentro de `getTypeSignature()`, cujo Javadoc só documenta `IllegalArgumentException`. O chamador recebe um resultado plausível e o bug não aparece, nem no `LogNode`. Isso contraria a recomendação de capturar exceções específicas e nunca ignorá-las em silêncio (*Effective Java*, itens 73 e 77). O mesmo padrão aparece em `FieldInfo.java:243`, `MethodInfo.java:360` e `ClassInfo.java:3945`.

### 8. Swallowed Exception: `ReflectionDriver.isAccessible` – PMD

```java
// src/main/java/nonapi/io/github/classgraph/reflection/ReflectionDriver.java:503
try {
    return (Boolean) canAccessMethod.invoke(fieldOrMethod, instance);
} catch (final Throwable e) {
    // Ignore
}
```

`ReflectionDriver` tem 11 dos 103 `EmptyCatchBlock` do projeto, e vários capturam `Throwable`. Isso inclui `OutOfMemoryError`, `StackOverflowError` e `ThreadDeath`, que nenhuma lógica de fallback de reflexão consegue tratar. Engolir um `Error` deixa a JVM num estado inconsistente e faz a falha aparecer depois, longe da causa. O correto é capturar `ReflectiveOperationException | RuntimeException`.

### 9. Inconsistent Synchronization: `AnnotationInfo.getParameterValues` × `ClassInfo` – SpotBugs

```java
// src/main/java/io/github/classgraph/AnnotationInfo.java:150 (sem lock)
if (classInfo.annotationDefaultParamValues != null
        && !classInfo.annotationDefaultParamValuesHasBeenConvertedToPrimitive) {
    classInfo.annotationDefaultParamValues.convertWrapperArraysToPrimitiveArrays(classInfo);
    classInfo.annotationDefaultParamValuesHasBeenConvertedToPrimitive = true;
}

// src/main/java/io/github/classgraph/ClassInfo.java:2331 (com lock)
synchronized (this) {
    ...
    if (!annotationDefaultParamValuesHasBeenConvertedToPrimitive) {
        annotationDefaultParamValues.convertWrapperArraysToPrimitiveArrays(this);
        annotationDefaultParamValuesHasBeenConvertedToPrimitive = true;
    }
```

O SpotBugs informa que o atributo fica sob lock só em 50% dos acessos. A leitura do código confirma: a mesma conversão lazy, que altera os elementos da lista, é feita em `ClassInfo` sob `synchronized(this)` e em `AnnotationInfo` sem lock nenhum, sobre o mesmo objeto `ClassInfo`. O próprio `ScanResult` já usa atribuição atômica "for thread safety" (`ScanResult.java:561`), o que mostra que consultas concorrentes são esperadas. Duas threads que chamam `getParameterValues(true)` ao mesmo tempo podem converter a lista em paralelo ou ler o flag `true` antes de a conversão estar visível, já que o campo não é `volatile` e não existe *happens-before*. É o caso clássico de check-then-act sem atomicidade (*Java Concurrency in Practice*, cap. 2). O SpotBugs registra outras 12 ocorrências da regra, em `ClassInfo`, `FieldInfo`, `MethodInfo` e `ClasspathElement`.

### 10. Mutable Global State: arrays públicos em `ClassLoaderHandlerRegistry` – SpotBugs

```java
// src/main/java/nonapi/io/github/classgraph/classloaderhandler/ClassLoaderHandlerRegistry.java:91
public static final String[] AUTOMATIC_LIB_DIR_PREFIXES = { "BOOT-INF/lib/", ... };
// :139
public static final String[] DEFAULT_PACKAGE_ROOT_PREFIXES = { "classes/", "test-classes/", ... };
```

`final` protege a referência, mas não o conteúdo. Qualquer código no classpath pode fazer `AUTOMATIC_LIB_DIR_PREFIXES[0] = "x"` e alterar o comportamento de todos os scans da JVM, inclusive os de outras bibliotecas que usam ClassGraph. É o achado de prioridade máxima do SpotBugs (`MS_MUTABLE_ARRAY`, High). O pacote `nonapi` indica que a API não é pública, mas o campo é `public`. Isso viola o encapsulamento e o item 15 de *Effective Java* ("minimize a acessibilidade; arrays públicos estáticos são quase sempre um erro").

### 11. Mutable Global State: `ClassGraph.CIRCUMVENT_ENCAPSULATION` – SpotBugs

```java
// src/main/java/io/github/classgraph/ClassGraph.java:135
public static CircumventEncapsulationMethod CIRCUMVENT_ENCAPSULATION = CircumventEncapsulationMethod.NONE;
```

O campo é uma variável global pública, não `final` e não `volatile`, que muda a estratégia de reflexão de toda a JVM. O Javadoc pede que ele seja definido "antes de interagir com ClassGraph de qualquer outra forma", e `ReflectionUtils.java:53` exige chamar outro método depois de alterá-lo. Esse protocolo temporal não é verificado pelo compilador. Sem `volatile`, também não há garantia de que outra thread veja o novo valor. O resultado é um acoplamento temporal escondido, além de um estado global que impede duas configurações diferentes no mesmo processo.

### 12. Exposed Internal Representation: `AnnotationInfo.getParameterValues` – SpotBugs

```java
// src/main/java/io/github/classgraph/AnnotationInfo.java:159
} else if (defaultParamValues == null) {
    return annotationParamValues;          // ArrayList interno, modificável
```

`AnnotationParameterValueList` herda de `PotentiallyUnmodifiableList`, que só bloqueia escrita depois de `makeUnmodifiable()`. Aqui a lista interna é devolvida sem essa chamada. Um chamador pode fazer `clear()` ou `add()` e corromper o resultado compartilhado do `ScanResult` para todas as outras consultas e threads. A maioria dos 64 `EI_EXPOSE_REP` do projeto é intencional (veja os falsos positivos), mas este caso viola o item 50 de *Effective Java* ("faça cópias defensivas quando necessário").

## Análise das Bad Smells

Os smells se concentram no núcleo do modelo de dados (`ClassInfo`, `Classfile`, `AnnotationInfo`) e nos parsers de baixo nível (`LogicalZipFile`). As métricas do CK confirmam o padrão: as distribuições de LOC, WMC e CBO têm mediana baixa (24, 7 e 3), mas os máximos ficam 3,5 a 6 vezes acima do P90 (LOC 1406 × 243; WMC 442 × 74; CBO 45 × 13), e são justamente essas classes. O projeto é, na maior parte, feito de classes pequenas, com alguns pontos de concentração.

**SOLID.** O God Class (S01) e os Long Methods (S02, S03) violam o Princípio da Responsabilidade Única. Em `ClassInfo`, o LCOM\* de 0,98 mostra que os grupos de métodos quase não compartilham estado, ou seja, a classe é a soma de várias classes menores. Os parsers de atributos e de diretório central ferem o Princípio Aberto/Fechado: um novo atributo do classfile ou uma nova extensão do formato zip exige editar o meio de um método de centenas de linhas, quando poderia ser uma nova implementação de *Strategy* ou de um leitor registrado numa tabela. A duplicação (S05, S06) mostra uma abstração que falta: cinco classes implementam o mesmo contrato de "elemento anotável". Com Java 8 como alvo (`<release>8</release>` no `pom.xml`), uma interface com *default methods* (o padrão *Template Method* via interface) resolveria isso sem mudar a API pública.

**Encapsulamento e estado compartilhado.** S10, S11 e S12 são variações do mesmo problema: estado interno mutável acessível de fora. Numa biblioteca que roda dentro de aplicações de terceiros (servidores de aplicação, Spring Boot, plugins), esse estado global pode ser alterado por qualquer outra dependência, e um defeito causado assim é difícil de reproduzir. O *Singleton* implícito em `CIRCUMVENT_ENCAPSULATION` impede ter duas configurações no mesmo processo e cria acoplamento temporal.

**Confiabilidade e concorrência.** S09 é o smell com maior risco de bug real. O `ScanResult` é consultado concorrentemente (ver `ScanResult.java:561`), e a inicialização lazy sem sincronização consistente pode produzir valores convertidos pela metade sob concorrência. Isso não aparece em testes de uma thread só. Os `catch` vazios (S07, S08) agravam o diagnóstico: quando algo dá errado, a exceção é descartada e o resultado degradado parece válido. Capturar `Throwable` também esconde `Error`s.

**Manutenção, extensibilidade e desempenho.** Métodos com WMC acima de 50 exigem pelo menos esse número de casos de teste para cobrir os caminhos independentes, o que explica parte da dificuldade de evoluir os parsers. Os smells encontrados não indicam problema de desempenho. As escolhas de baixo nível (mmap, `System.gc()` controlado, leitura direta de bytes) são deliberadas e documentadas. O custo está em manutenção e confiabilidade, não em velocidade.

**Prioridade sugerida.** (1) S09, S10 e S12: correções pequenas e localizadas que eliminam riscos de corrupção de estado. (2) S07 e S08: estreitar os `catch` e registrar no `LogNode`. (3) S05 e S06: extrair a interface com *default methods*. (4) S01 a S04: refatorações maiores, a fazer de forma incremental com cobertura de testes.

## Falsos positivos considerados

| Candidato | Fonte | Motivo do descarte |
|---|---|---|
| 7 `EmptyCatchBlock` em `ClassGraphClassLoader.findClass` (linhas 149–242) | PMD | Cadeia de delegação intencional: `ClassNotFoundException` de um loader significa "tente o próximo"; `LinkageError` é guardado e relançado. |
| `EmptyCatchBlock` em `close()` (`Resource:437`, `FileSlice:590`, `PathSlice:275` etc.) | PMD | Ignorar falha no fechamento durante liberação é prática aceita; não há ação de recuperação possível. |
| `EmptyCatchBlock` em `<clinit>` de detecção de API (`ProxyingInputStream:69–89`, `JSONUtils:59–69`) | PMD | Detecção de recurso por versão da JVM (`NoSuchMethodException` → método ausente); o campo `null` é o resultado esperado. |
| `DM_GC` em `FileUtils.freeUnreachableBuffers` (`FileUtils.java:1122`) | SpotBugs | `System.gc()` deliberado e documentado para liberar `MappedByteBuffer` antes de apagar arquivos (Windows), com timeout limitado. |
| Maioria dos 64 `EI_EXPOSE_REP` (ex.: `ArrayClassInfo.getElementClassInfo:146`) | SpotBugs | Devolvem nós do grafo de objetos (`ClassInfo`, `TypeSignature`), que são compartilhados por design; só as listas mutáveis (S12) foram confirmadas. |
| 54 `RV_RETURN_VALUE_IGNORED_INFERRED` (ex.: `ClassGraph.java:1201`) | SpotBugs | O valor ignorado é o `LogNode` devolvido por `log(...)` para encadeamento. |
| `AvoidUsingOctalValues` / `BIT_SIGNED_CHECK` em `ClasspathElementZip.java:395–415` | PMD / SpotBugs | Literais octais (`0400`) são a notação idiomática de permissões POSIX; o resultado é correto para esses bits. |
| `NP_NULL_ON_SOME_PATH_FROM_RETURN_VALUE` em `ClasspathElementDir.java:605` | SpotBugs | `Path.getFileName()` só devolve `null` para a raiz do sistema de arquivos, o que não ocorre numa entrada de listagem de diretório. |
| `JumbledIncrementer` em `LogicalZipFile.java:417` | PMD | O laço interno avança o mesmo índice de propósito para pular uma linha do manifest; é legível no contexto (mas está contido em S02). |
| `ClassLoaderHandlerRegistry` com CBO 21 e LCOM\* 1,0 | CK | O alto acoplamento vem da lista de registro de todos os handlers; é um registro, não uma God Class (WMC 1). |
