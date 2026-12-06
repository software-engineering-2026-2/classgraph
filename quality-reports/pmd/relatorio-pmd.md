# Relatório PMD — ClassGraph 4.8.196

**Data:** 2026-10-29 · **Autor:** Rafael Serey · **Commit:** `8f16afe2`
**Ferramentas utilizadas:** PMD 7.17.0 via `maven-pmd-plugin` 3.28.0, *ruleset* padrão do plugin (`/rulesets/java/maven-pmd-plugin-default.xml`, porque o `pom.xml` não configura PMD), `minimumPriority=5` (todas as prioridades). O CPD 7.17.0 rodou como etapa opcional, com o mínimo padrão de 100 tokens.

Arquivos: [XML bruto](raw/pmd.xml) · [HTML do plugin](raw/pmd.html) · [CSV completo](achados.csv) · [CPD XML](raw/cpd.xml) · [CPD HTML](raw/cpd.html) · logs: [xml](raw/pmd-xml.log), [html](raw/pmd-html.log), [cpd](raw/cpd.log)

Severidade (mapeamento do plano): prioridade 1 = High, 2 e 3 = Medium, 4 = Low, 5 = Info. Na execução apareceram só as prioridades 3 (151, Medium) e 4 (34, Low).

## Totais

| Categoria PMD | Regra | Severidade | Ocorrências |
|---|---|---|---|
| Error Prone | EmptyCatchBlock | Medium | 103 |
| Design | UselessOverridingMethod | Medium | 21 |
| Code Style | UnnecessaryFullyQualifiedName | Low | 18 |
| Code Style | UselessParentheses | Low | 13 |
| Code Style | UnnecessaryModifier | Medium | 11 |
| Error Prone | AvoidUsingOctalValues | Medium | 6 |
| Code Style | EmptyControlStatement | Medium | 5 |
| Code Style | UnnecessaryImport | Low | 3 |
| Design | CollapsibleIfStatements | Medium | 2 |
| Code Style | UnnecessaryReturn | Medium | 1 |
| Error Prone | JumbledIncrementer | Medium | 1 |
| Multithreading | AvoidThreadGroup | Medium | 1 |
| **Total** | **12 regras** | | **185** |

Arquivos mais afetados: `ResourceList.java` (14), `ClassInfo.java` (14), `JSONUtils.java` (11), `ClasspathElementZip.java` (9), `ClassGraphClassLoader.java` (7), `FileUtils.java`, `InfoList.java`, `ClasspathElementDir.java` e `ReflectionDriver.java` (6 cada).

CPD: **5 duplicações** de 45 a 102 linhas, todas analisadas em `bad-smells/relatorio-bad-smells.md` (S05, S06), mais uma entre `FileSlice.java:331–375` e `PathSlice.java:197–240` (45 linhas, 130 tokens).

## Análise das Métricas

1. **EmptyCatchBlock** (Error Prone, 103). Um bloco `catch` sem instruções, mesmo com o comentário `// Ignore`, faz a falha desaparecer. Exemplos: `ClassInfo.java:3461` captura `Exception`, e `ReflectionDriver.java:505` captura `Throwable`. **Correção:** capturar só a exceção esperada, registrar no `LogNode` quando houver um e nunca capturar `Throwable`/`Error`. Nos casos intencionais (delegação em `ClassGraphClassLoader.findClass`, `close()`, detecção de API em `<clinit>`), nomear a variável `ignored` para documentar a intenção e silenciar a regra.
2. **UselessOverridingMethod** (Design, 21). O método só chama `super`. Exemplos: `ArrayClassInfo.java:216` (`equals`) e `ArraySlice`, `FileSlice` e `PathSlice` (`equals`/`hashCode`). **Atenção:** 10 ocorrências, em `InfoList.java` (6) e `ResourceList.java` (4), são intencionais. O commit `f0f3d2d4` (#945) declarou `add`, `remove` e `set` nessas classes para que o mockk consiga mocká-las (o javac 8 não gera as *bridge methods* públicas). As de `equals`/`hashCode` têm o comentário "Keep Scrutinizer happy". **Correção:** remover só as sobrescritas sem motivo documentado e suprimir as demais com `@SuppressWarnings("PMD.UselessOverridingMethod")` e um comentário.
3. **UnnecessaryFullyQualifiedName** (Code Style, 18). Um nome qualificado é usado onde o tipo ou membro já está em escopo, como `AnnotationInfoList.EMPTY_LIST` dentro de `AnnotationInfoList.java:362`. **Correção:** usar o nome simples.
4. **UselessParentheses** (Code Style, 13). Parênteses redundantes, por exemplo `(fieldModifierFlags & 0x0001) == 0x0001` em `Classfile.java:1490`. **Correção:** opcional. Em expressões com operadores de bits, os parênteses ajudam a leitura, e a regra pode ser desativada.
5. **UnnecessaryModifier** (Code Style, 11). Modificadores implícitos, como `static` num `enum` aninhado (`ClassGraph.java:106`) ou `public` em membros de interface. **Correção:** remover.
6. **AvoidUsingOctalValues** (Error Prone, 6). Literais octais em `ClasspathElementZip.java:395–415` (`0400`, `0200` …). Aqui é a notação idiomática de permissões POSIX e está correta. **Correção:** substituir por constantes nomeadas (`OWNER_READ = 0400`) ou suprimir com justificativa.
7. **EmptyControlStatement** (Code Style, 5). `if`/`else` com corpo vazio, como `Classfile.java:371` e `:389`, `LogicalZipFile.java:792` e `FileUtils.java:251`. Em `Classfile.java:371` o ramo vazio é só um comentário ("Should not be possible -- ignore"). **Correção:** inverter a condição ou usar *guard clause*.
8. **UnnecessaryImport** (Code Style, 3). Imports não usados em `ArrayClassInfo.java:31–34` (`Map`, `Set`, `LogNode`). **Correção:** remover.
9. **CollapsibleIfStatements** (Design, 2). Dois `if` aninhados sem `else` que podem ser combinados (`ClasspathFinder.java:178`, `ClasspathOrder.java:450`). **Correção:** combinar com `&&`.
10. **UnnecessaryReturn** (Code Style, 1). Um `return;` no final de um método `void` em `ClasspathElementModule.java:124`. **Correção:** remover.
11. **JumbledIncrementer** (Error Prone, 1). O laço interno modifica o índice do laço externo (`LogicalZipFile.java:417`). Aqui é intencional, para pular linhas do manifest, mas o padrão é propenso a erro. **Correção:** extrair um método `skipToNextKey(i)` que devolva o novo índice.
12. **AvoidThreadGroup** (Multithreading, 1). `SimpleThreadFactory.java:94` usa `ThreadGroup`, que não é thread-safe e está obsoleto. É usado só para respeitar o `SecurityManager`, quando presente. **Correção:** usar `Thread.currentThread().getThreadGroup()` só como fallback, ou remover junto com o suporte a `SecurityManager`.

## Análise dos resultados

O PMD encontrou **185 ocorrências** de 12 regras em 141 arquivos (média de 1,3 por arquivo). Nenhuma tem prioridade 1 ou 2.

**Legibilidade e manutenção (65 ocorrências).** `UnnecessaryFullyQualifiedName` (18), `UselessParentheses` (13), `UnnecessaryModifier` (11), `EmptyControlStatement` (5), `UnnecessaryImport` (3), `CollapsibleIfStatements` (2), `UnnecessaryReturn` (1), `JumbledIncrementer` (1) e as 11 sobrescritas inúteis sem justificativa de `UselessOverridingMethod`. São correções mecânicas que deixam o código mais limpo, mas não mudam o comportamento.

**Eficiência e desempenho.** Nenhuma regra de desempenho foi disparada pelo *ruleset* padrão. Os pontos de desempenho apareceram só no SpotBugs (`SIC_INNER_SHOULD_BE_STATIC_ANON`).

**Falhas críticas em tempo de execução (110 ocorrências).** Este grupo concentra o risco. Os 103 `EmptyCatchBlock` são 56% de todos os achados. Classificados pelo método onde aparecem, 35 estão em padrões claramente intencionais: 15 em `<clinit>` (detecção de API), 13 em `close()`/`closeInstance()` e 7 na delegação de `ClassGraphClassLoader`. Dos 103, 39 capturam `Exception` ou `Throwable`. Esses casos amplos (como `ClassInfo.java:3461` e `ReflectionDriver.java:505`) (como `ClassInfo.java:3461` e `ReflectionDriver.java:505`) podem esconder `NullPointerException` e `Error`s e devolver resultados degradados sem aviso (bad smells S07 e S08). Os 6 `AvoidUsingOctalValues` estão corretos no contexto. O `AvoidThreadGroup` é um risco de concorrência em ambiente legado.

**Conclusão.** O ClassGraph tem um código consistente do ponto de vista do PMD: poucas regras disparadas e nenhuma de alta prioridade. A ação recomendada é revisar os `catch` vazios que capturam tipos amplos e adicionar um *ruleset* próprio ao build, com as supressões justificadas acima, para que o PMD passe a barrar regressões.
