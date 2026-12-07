# Seção 12 — medição “depois”

Status em 2026-12-07: **aguardando** a integração da Parte A na
`feat/refactorings`. O baseline “antes” está em [`../antes/README.md`](../antes/README.md).

## Escopo congelado

Manter o mesmo escopo, JDK, versões, opções e exclusões do “antes”:

- código de produção: `src/main/java`, sem `src/test/java`;
- JDK 17 para build/testes; Checkstyle 14.3.0 com JDK 21;
- PMD/CPD 7.17.0 (`minimumPriority=5`), SpotBugs 4.10.5 (`effort=Max`,
  `threshold=Low`), CK 0.7.0, cloc 2.12;
- alvo: `ClasspathOrder.addClasspathEntry` e a classe `ClasspathOrder`;
- métricas de projeto/pacote: mesmo recorte do “antes” (`src/main/java`;
  pacote `nonapi.io.github.classgraph.classpath` quando aplicável).

## Atalho

```bash
bash quality-reports/section12/comandos-secao12.sh \
  --repo <worktree-code> \
  --out quality-reports/section12/depois \
  --label "DEPOIS"
```

O script roda compilação/testes, CK, cloc, Checkstyle, PMD/CPD e SpotBugs, e
gera os resumos. Ajuste/omita etapas com `--skip-*` se necessário. O Metrics
continua externo.

## Checklist

- [ ] Confirmar que a `feat/refactorings` integrada contém apenas os commits da
      Parte A (e, se houver, da Parte B) e que `src/`/`pom.xml` não têm lixo.
- [ ] Registrar `git log --oneline 8f16afe2..HEAD` e
      `git diff --stat 8f16afe2..HEAD`.
- [ ] Compilar: `./mvnw -B -DskipTests compile`.
- [ ] Rodar a suíte completa e os testes direcionados; comparar com
      **776/0/0/7** e **15/0/0/3**.
- [ ] CK 0.7.0: gerar `ck/class.csv`, `ck/method.csv` e `ck/resumo.txt`.
- [ ] cloc 2.12: gerar `cloc-main.txt`, `cloc-summary.csv`,
      `cloc-by-file.csv` e `cloc/resumo.txt`.
- [ ] Checkstyle: gerar XML/HTML/CSV e `checkstyle/resumo.txt` (JDK 21).
- [ ] PMD/CPD: gerar XML/HTML, `pmd/achados.csv` e `pmd/resumo.txt`.
- [ ] SpotBugs: gerar XML/HTML, `spotbugs/achados.csv` e `spotbugs/resumo.txt`.
- [ ] Metrics produção-only: receber o XML do Kayamori (mesmo escopo do “antes”);
      salvar em `metrics/` com data e SHA-256.
- [ ] Preencher a tabela “depois” e a análise crítica no
      [`../relatorio-secao12.md`](../relatorio-secao12.md).
- [ ] Conectar os diffs de cada commit e o diff final no relatório.
- [ ] Atualizar `SHA256SUMS` com os novos artefatos.

## Estrutura esperada

```text
depois/
├── README.md
├── comportamento/   compile.log, test.log, testes-direcionados.log, resumo.txt
├── ck/              class.csv, method.csv, ck.log, resumo.txt
├── cloc/            cloc-main.txt, cloc-summary.csv, cloc-by-file.csv, resumo.txt
├── checkstyle/      checkstyle-result.xml, checkstyle-warnings.csv, checkstyle.html, resumo.txt
├── pmd/             pmd.xml, pmd.html, cpd.xml, cpd.html, achados.csv, resumo.txt
├── spotbugs/        spotbugsXml.xml, spotbugs.html, achados.csv, resumo.txt
└── metrics/         metrics-4.8.196-<data>-producao.xml
```

## Observações

- Não usar o XML de escopo amplo (`../antes/metrics/...-escopo-amplo.xml`) como
  “depois”; ele inclui testes/dependências e não é comparável.
- Métricas de pacote podem ficar estáveis; registrar e explicar em vez de
  forçar mudança.
- Se alguma ferramenta não estiver disponível, registrar “não disponível” e
  seguir; não inventar valores.
