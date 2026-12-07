# Metrics externo — baseline da Seção 12

## Proveniência

| Item | Valor |
|---|---|
| Autor | Kayamori (execução externa, outra máquina) |
| Ferramenta | Eclipse Metrics (`http://metrics.sourceforge.net/2003/Metrics-First-Flat`) |
| Versão/projeto | `classgraph-4.8.196` |
| Data no XML | 2026-12-03 |
| Arquivo | `metrics-4.8.196-2026-12-03-escopo-amplo.xml` |
| SHA-256 | ver `SHA256SUMS` em `../` |

## Conteúdo

- 23 métricas, 21.589 valores, 158 pacotes nomeados (+1 pacote default; 159 entradas distintas).
- Métricas: VG, PAR, NBD, CA, CE, RMI, RMA, RMD, DIT, WMC, NSC, NORM, LCOM,
  NOF, NSF, NOM, NSM, SIX, NOC, NOI, NOP, TLOC, MLOC.
- `NOP=13` e `TLOC=27.402`, compatíveis com `src/main/java`.

## Problema de escopo (não usar como baseline final)

O XML inclui `src/test/java` e dependências de teste:

- 8.099 valores com `source="*Test.java"`;
- 3.035 valores em pacotes `.issues.*`;
- 1.060 em pacotes `.test.*`;
- 48 em `org.apache.*`;
- 158 pacotes nomeados (+1 default).

Além disso, os atributos agregados (`avg`, `stddev`, `max`, `total`) não são a
média/soma simples da lista de `<Value>`; eles parecem ter sido calculados em um
subconjunto de produção (provavelmente sem classes anônimas). Por isso, filtrar
apenas as linhas de teste deixaria o XML internamente inconsistente.

## Decisão

- Este arquivo fica como **auxiliar** e não entra na tabela antes/depois.
- Foi solicitado ao Kayamori um **rerun produção-only** (apenas `src/main/java`,
  sem `src/test/java` e sem dependências de teste), no mesmo commit `8f16afe2`.
- O arquivo final será salvo como:
  `metrics-4.8.196-<data>-producao.xml`.
- Depois da Parte A, o Kayamori reroda o "depois" com a mesma configuração.

## Validação do rerun de produção

- 23 métricas e `scope="classgraph-4.8.196"`.
- `NOP=13`.
- Nenhum pacote `io.github.classgraph.test.*`, `.issues.*`, `com.xyz.*`,
  `org.apache.*`, `org.jboss.*` ou `io.quarkus.*`.
- `addClasspathEntry` e `ClasspathOrder` presentes.
- Registrar data, autor, caminho e SHA-256.
