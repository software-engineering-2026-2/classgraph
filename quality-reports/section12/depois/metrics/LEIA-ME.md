# Metrics externo — “depois” da Seção 12

## Status

**RECEBIDO e validado (2026-12-13).** XML produção-only do commit `f1a656c1`
(`feat/refactorings`). Valores extraídos em [`resumo.txt`](resumo.txt).

O par **“antes” produção-only (`8f16afe2`) também chegou em 2026-12-13**, com a
mesma configuração: ver
[`../../antes/metrics/LEIA-ME.md`](../../antes/metrics/LEIA-ME.md). A comparação
antes → depois está em
[`../../antes/metrics/resumo.txt`](../../antes/metrics/resumo.txt).

## Proveniência

| Item | Valor |
|---|---|
| Autor | Kayamori (Eclipse IDE, macOS) |
| Ferramenta | Eclipse Metrics (`http://metrics.sourceforge.net/2003/Metrics-First-Flat`) |
| Commit medido | `f1a656c1a` (`feat/refactorings`), worktree destacado sem alterações em `src/` |
| Data no XML | 2026-12-13 |
| Arquivo | `metrics-4.8.196-2026-12-13-producao.xml` (exportado como `AfterRefactor` e renomeado) |
| SHA-256 | `1d19578bfaf63de3d01cd70222a537ee8273a9a95407a8c1db8e0ddc97d1c6ec` (também em `../SHA256SUMS`) |
| `scope` no XML | `classgraph-metrics-depois-f1a656c1a` (nome do projeto Eclipse, não `classgraph-4.8.196`) |

## Configuração do projeto Eclipse (repetir no “antes”)

O XML de escopo amplo do baseline misturou testes porque o projeto Eclipse
importado pelo m2e inclui `src/test/java`, `src/test/perf` e as dependências de
teste. Para o rerun, o projeto foi montado à parte, só com produção:

- Import como *Existing Projects into Workspace* (não *Existing Maven Projects*).
- `.project` com as natures `javanature` e `net.sourceforge.metrics.nature`,
  **sem** a nature do m2e (para o m2e não recolocar as pastas de teste).
- `.classpath` com uma única pasta-fonte, `src/main/java`; JRE JavaSE-1.8; e só
  as duas libs que a produção usa, como jars do `~/.m2`:
  `narcissus-1.0.13.jar` e `org.eclipse.jdt.annotation-2.4.100.jar`.
- Antes de medir, `javac --release 8` com essas duas libs compilou os 141
  arquivos (276 classes) sem erro.

## Validação

| Critério | Resultado |
|---|---|
| 23 métricas | ✅ |
| `NOP=13` | ✅ 13 pacotes de produção |
| Sem `io.github.classgraph.test.*`, `.issues.*`, `com.xyz.*`, `org.apache.*`, `org.jboss.*`, `io.quarkus.*` | ✅ nenhum |
| Fontes do XML × `src/main/java` | ✅ 141 × 141, conjuntos idênticos |
| `ClasspathOrder` e `addClasspathEntry` presentes | ✅ |
| TLOC × cloc de produção | ✅ 27.433 = 27.433 |
| Coerência com o CK | ✅ `ClasspathOrder`: NOM+NSM = 27 = CK NOM; NOF+NSF = 7 = CK NOF |

O único fonte com “Test” no nome é
`ParentLastDelegationOrderTestClassLoaderHandler.java`, que fica em
`src/main/java` e é produção.

## Limitações

- **Agregados do plugin:** `avg`/`total` não são a média/soma simples dos
  `<Value>` listados (ex.: NOM soma 1.831 em 270 tipos, `total=1716`); os `max`
  conferem. É o mesmo comportamento do XML do baseline e não indica
  contaminação por testes. Comparar antes/depois sempre pelo mesmo critério.
- **Overloads:** o XML não distingue `addClasspathEntry` público e privado pela
  assinatura. A atribuição (público VG 11; privado VG 15) foi feita contando os
  pontos de decisão no código e confere com o WMC 11 do CK. O privado não mudou
  na refatoração e tem os mesmos valores no XML do “antes”.
- **`scope`:** difere de `classgraph-4.8.196` só pelo nome do projeto Eclipse.
  O “antes” deve ser exportado de um projeto montado do mesmo jeito.

## Não usar

O XML `../antes/metrics/metrics-4.8.196-2026-12-03-escopo-amplo.xml` inclui
testes/dependências e tem agregados inconsistentes para produção; ele é apenas
auxiliar e não serve como par deste arquivo.
