# Seção 12 — medição “depois”

Status em 2026-12-10: **concluída** no commit `f1a656c1` (`feat/refactorings`).
O baseline “antes” está em [`../antes/README.md`](../antes/README.md) e a análise
consolidada em [`../relatorio-secao12.md`](../relatorio-secao12.md).

- **JDK de build/testes:** Temurin 17.0.21.1
- **Checkstyle:** JDK 21
- **Maven:** 3.9.16 (wrapper)
- **Escopo:** `src/main/java` (produção), sem testes nem dependências
- **Metrics:** XML produção-only **recebido e validado** (2026-12-13) em
  [`metrics/`](metrics/LEIA-ME.md); par “antes” produção-only em
  [`../antes/metrics/`](../antes/metrics/LEIA-ME.md)

## Resultado

| Ferramenta | Antes | Depois |
|---|---:|---:|
| Suíte completa | 776/0/0/7 | **781/0/0/7** |
| Direcionados | 15/0/0/3 | **20/0/0/3** |
| Checkstyle | 418 | **411** |
| PMD | 185 | **182** |
| SpotBugs | 373 | **376** |
| CPD | 0 | **0** |
| CK `ClasspathOrder` | WMC 134; LOC 379 | **WMC 135; LOC 405** |
| CK `addClasspathEntry` | WMC 72; LOC 189 | **WMC 11; LOC 30** |
| cloc (produção) | 27.402 | **27.433** |
| cloc (código total) | 27.466 | **27.550** |
| Metrics `ClasspathOrder` | WMC 115; NOM 12 + NSM 1; LCOM 0,817 | **WMC 125; NOM 19 + NSM 8; LCOM 0,822** |
| Metrics `addClasspathEntry` | VG 59; NBD 7; PAR 4; MLOC 211 | **VG 11; NBD 2; PAR 4; MLOC 41** |
| Metrics pacote `classpath` | CA 26; CE 7; RMI 0,212; RMA 0; RMD 0,788 | **igual** |
| Metrics projeto | NOP 13; TLOC 27.402; NOC 217; NOI 28; 1 ciclo (12 pacotes) | **igual, exceto TLOC 27.433** |

Churn: 2 arquivos, `473+/199−` (672 linhas alteradas; 596 na produção).
Delta líquido: **+198** na produção e **+274** no total (todas as linhas).
Delta de código: **+31** na produção e **+84** incluindo o teste alterado.
A diferença entre 31 e 84 é o teste (`ClasspathOrderTest.java`: 64 → 117 LOC).

## Escopo congelado

Manter o mesmo escopo, JDK, versões, opções e exclusões do “antes”:

- código de produção: `src/main/java`, sem `src/test/java`;
- JDK 17 para build/testes; Checkstyle 14.3.0 com JDK 21;
- PMD/CPD 7.17.0 (`minimumPriority=5`), SpotBugs 4.10.5 (`effort=Max`,
  `threshold=Low`), CK 0.7.0, cloc 2.12;
- alvo: `ClasspathOrder.addClasspathEntry` (linhas 766–804 no “depois”) e a
  classe `ClasspathOrder`;
- métricas de projeto/pacote: mesmo recorte do “antes” (`src/main/java`;
  pacote `nonapi.io.github.classgraph.classpath` quando aplicável).

## Atalho

```bash
bash quality-reports/section12/comandos-secao12.sh \
  --repo /tmp/opencode/classgraph-after \
  --out quality-reports/section12/depois \
  --label "DEPOIS"
```

O script roda compilação/testes, CK, cloc, Checkstyle, PMD/CPD e SpotBugs, e
gera os resumos. O Checkstyle detecta o intervalo real do método alvo; CK e
cloc 2.12 são baixados para `/tmp/opencode` se necessário. O Metrics continua
externo (Eclipse IDE); a configuração do projeto produção-only está em
[`metrics/LEIA-ME.md`](metrics/LEIA-ME.md).

## Checklist

- [x] Confirmar que a `feat/refactorings` integrada contém apenas os commits da
      Parte A; `src/`/`pom.xml` sem lixo.
- [x] Registrar `git log --oneline 8f16afe2..HEAD` e
      `git diff --stat 8f16afe2..HEAD`.
- [x] Compilar: `./mvnw -B -DskipTests compile`.
- [x] Rodar a suíte completa e os testes direcionados: **781/0/0/7** e
      **20/0/0/3**.
- [x] CK 0.7.0: `ck/class.csv`, `ck/method.csv`, `ck/resumo.txt`.
- [x] cloc 2.12: `cloc-main.txt`, `cloc-summary.csv`, `cloc-by-file.csv`,
      `cloc/resumo.txt`.
- [x] Checkstyle: XML/HTML/CSV e `checkstyle/resumo.txt` (JDK 21).
- [x] PMD/CPD: XML/HTML, `pmd/achados.csv`, `pmd/resumo.txt`.
- [x] SpotBugs: XML/HTML, `spotbugs/achados.csv`, `spotbugs/resumo.txt`.
- [x] Metrics produção-only: XML do Kayamori recebido em 2026-12-13, validado e
      salvo em `metrics/` com data e SHA-256; o par “antes” está em
      `../antes/metrics/`.
- [x] Preencher a tabela “depois” e a análise crítica no
      [`../relatorio-secao12.md`](../relatorio-secao12.md).
- [x] Conectar os diffs de cada commit e o diff final no relatório.
- [x] Atualizar `SHA256SUMS` com os novos artefatos.

## Estrutura

```text
depois/
├── README.md
├── SHA256SUMS
├── comportamento/   compile.log, test.log, testes-direcionados.log, resumo.txt
├── ck/              class.csv, method.csv, ck.log, resumo.txt
├── cloc/            cloc-main.txt, cloc-summary.csv, cloc-by-file.csv, resumo.txt
├── checkstyle/      checkstyle-result.xml, checkstyle-warnings.csv, checkstyle.html, resumo.txt
├── pmd/             pmd.xml, pmd.html, cpd.xml, cpd.html, achados.csv, resumo.txt
├── spotbugs/        spotbugsXml.xml, spotbugs.html, achados.csv, resumo.txt
└── metrics/         metrics-4.8.196-2026-12-13-producao.xml, resumo.txt, LEIA-ME.md
```

## Observações

- **SpotBugs:** o total subiu 373 → 376 e o alvo 5 → 8. `NP` e `REC_CATCH` do
  alvo sumiram, mas `RV_RETURN_VALUE_IGNORED_INFERRED` subiu de 1 para 6 no alvo
  (54 → 59 no projeto) por causa dos métodos de log extraídos. Registrar como
  custo, não como ganho.
- **PMD:** resta 1 `EmptyCatchBlock` no alvo (`addStandardClasspathEntry`,
  linhas 467–469), fallback intencional com “Fall through”.
- **Checkstyle:** o método alvo não tem mais avisos; restam 4 avisos estruturais
  no arquivo (`FileLength`, `ConstantName`, uma `LineLength` e
  `CyclomaticComplexity` 20 no overload privado).
- Não usar o XML de escopo amplo (`../antes/metrics/...-escopo-amplo.xml`) como
  par do “depois”; ele inclui testes/dependências e não é comparável.
- **Metrics:** os agregados `avg`/`total` do plugin não são a média/soma simples
  dos valores listados (mesmo comportamento do baseline); ver
  [`metrics/LEIA-ME.md`](metrics/LEIA-ME.md).
- Métricas de pacote podem ficar estáveis; registrar e explicar em vez de
  forçar mudança.
