# Metrics externo — “depois” da Seção 12

## Status

**PENDENTE (Kayamori/IDE).** A medição oficial de produção ainda não foi
recebida. Esta pasta deve permanecer aberta; não preencher a linha “Metrics” da
tabela antes/depois com o XML de escopo amplo.

## O que pedir

- Rerun no commit `f1a656c1` (`feat/refactorings`), com o mesmo recorte do
  “antes”: apenas `src/main/java`, sem `src/test/java` e sem dependências.
- Mesma ferramenta/configuração do baseline (Eclipse Metrics).
- Arquivo esperado: `metrics-4.8.196-<data>-producao.xml`.
- Registrar autor, data, caminho e SHA-256.

## Validação

- 23 métricas e `scope="classgraph-4.8.196"`.
- `NOP=13`.
- Nenhum pacote de teste/dependência (`io.github.classgraph.test.*`, `.issues.*`,
  `com.xyz.*`, `org.apache.*`, `org.jboss.*`, `io.quarkus.*`).
- `ClasspathOrder` e `addClasspathEntry` presentes.
- Coerência com `TLOC=27.433` do cloc de produção.

## Não usar

O XML `../antes/metrics/metrics-4.8.196-2026-12-03-escopo-amplo.xml` inclui
testes/dependências e tem agregados inconsistentes para produção; ele é apenas
auxiliar e não serve como “depois”.
