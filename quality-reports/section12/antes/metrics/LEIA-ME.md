# Metrics externo — baseline da Seção 12

> **Status 2026-12-13:** rerun produção-only do baseline (`8f16afe2`)
> **RECEBIDO e validado**: `metrics-4.8.196-2026-12-13-producao.xml`. Valores e
> comparação com o “depois” em [`resumo.txt`](resumo.txt). O XML de escopo amplo
> de 2026-12-03 continua aqui só como auxiliar (ver abaixo).

## Baseline produção-only (oficial)

### Proveniência

| Item | Valor |
|---|---|
| Autor | Kayamori (Eclipse IDE, macOS) |
| Ferramenta | Eclipse Metrics (`http://metrics.sourceforge.net/2003/Metrics-First-Flat`) |
| Commit medido | `8f16afe2a` (`classgraph-4.8.196`), worktree destacado sem alterações em `src/` |
| Data no XML | 2026-12-13 |
| Arquivo | `metrics-4.8.196-2026-12-13-producao.xml` (exportado como `BeforeRefact` e renomeado) |
| SHA-256 | `f030be862f17de3cd3acc576481edbc7dcd40cdeb33b5d0e062d877ea865c4f2` (também em `../SHA256SUMS`) |
| `scope` no XML | `classgraph-metrics-antes-8f16afe2a` (nome do projeto Eclipse, não `classgraph-4.8.196`) |
| Configuração | idêntica à do “depois”: só `src/main/java`, sem nature m2e, libs `narcissus` e `jdt.annotation`; ver [`../../depois/metrics/LEIA-ME.md`](../../depois/metrics/LEIA-ME.md) |

### Validação

| Critério | Resultado |
|---|---|
| 23 métricas | ✅ (11.181 valores) |
| `NOP=13` | ✅ 13 pacotes de produção |
| Sem `io.github.classgraph.test.*`, `.issues.*`, `com.xyz.*`, `org.apache.*`, `org.jboss.*`, `io.quarkus.*` | ✅ nenhum |
| Fontes do XML × `src/main/java` do `8f16afe2` | ✅ 141 × 141, conjuntos idênticos |
| `ClasspathOrder` e `addClasspathEntry` presentes | ✅ |
| TLOC × cloc de produção do “antes” | ✅ 27.402 = 27.402 |
| É mesmo o `8f16afe2` | ✅ nenhum dos métodos extraídos pela Parte A; `addClasspathEntry` público com VG 59 / MLOC 211 |
| Coerência com o CK | ✅ `ClasspathOrder`: NOM+NSM = 13 = CK NOM; NOF+NSF = 7 = CK NOF |

### Limitações

- Os agregados `avg`/`total` do plugin não são a média/soma simples dos
  `<Value>` (mesmo comportamento do “depois”). A comparação usa os valores do
  plugin nos dois XMLs, nunca misturando com valores recalculados.
- O overload privado `addClasspathEntry(Object, String, ClassLoader, ScanSpec)`
  não foi alterado e tem VG 15 / NBD 5 / MLOC 61 nos dois XMLs, o que confirma
  qual valor é do método público em cada um.

## XML auxiliar de escopo amplo (não usar na tabela)

| Item | Valor |
|---|---|
| Autor | Kayamori (execução externa, outra máquina) |
| Versão/projeto | `classgraph-4.8.196` |
| Data no XML | 2026-12-03 |
| Arquivo | `metrics-4.8.196-2026-12-03-escopo-amplo.xml` |
| SHA-256 | ver `SHA256SUMS` em `../` |

### Conteúdo

- 23 métricas, 21.589 valores, 158 pacotes nomeados (+1 pacote default; 159 entradas distintas).
- Métricas: VG, PAR, NBD, CA, CE, RMI, RMA, RMD, DIT, WMC, NSC, NORM, LCOM,
  NOF, NSF, NOM, NSM, SIX, NOC, NOI, NOP, TLOC, MLOC.
- `NOP=13` e `TLOC=27.402`, compatíveis com `src/main/java`.

### Problema de escopo

O XML inclui `src/test/java` e dependências de teste:

- 8.099 valores com `source="*Test.java"`;
- 3.035 valores em pacotes `.issues.*`;
- 1.060 em pacotes `.test.*`;
- 48 em `org.apache.*`;
- 158 pacotes nomeados (+1 default).

Além disso, os atributos agregados (`avg`, `stddev`, `max`, `total`) não são a
média/soma simples da lista de `<Value>`. Por isso, filtrar apenas as linhas de
teste deixaria o XML internamente inconsistente.

### Decisão

- Este arquivo fica como **auxiliar** e não entra na tabela antes/depois.
- Foi substituído pelo rerun produção-only de 2026-12-13 (acima), feito no mesmo
  commit `8f16afe2` e com a mesma configuração do “depois”.
