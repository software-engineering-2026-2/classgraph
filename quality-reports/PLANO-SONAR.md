# Plano: SonarQube no ClassGraph 4.8.196 (ES 26.2)

Plano para adicionar o SonarQube à análise de qualidade já feita com CK, cloc, SpotBugs, PMD/CPD e bad smells no ClassGraph. Registrado em 2026-11-08.

## Decisões confirmadas

- **Infraestrutura:** SonarQube Community Build local, instalado via ZIP em `/tmp/opencode`.
- **Escopo:** somente código de produção, `src/main/java` (141 arquivos Java).
- **Testes:** fora do escopo (`src/test/java` não será analisado).
- **Cobertura:** fora do escopo; não será configurado JaCoCo.
- **Entrega:** relatórios locais em `quality-reports/sonar/`; não é necessário link público.
- **Preservação:** `src/` e `pom.xml` não serão alterados; nenhum commit ou push será feito.
- **Comparação:** os resultados serão confrontados com SpotBugs, PMD/CPD e os 12 bad smells já documentados.

O SonarQube é uma terceira ferramenta de análise; não substitui nem invalida os resultados anteriores.

## 1. Estado verificado (somente leitura)

| Item | Valor |
|---|---|
| Repositório | `/home/rafael/classgraph` |
| Fork | `software-engineering-2026-2/classgraph` |
| Branch | `main` |
| Commit | `8f16afe2a8483bd8e5f020da31e9b870fb267f4c` |
| Versão | 4.8.196 (`pom.xml`) |
| Código de produção | 141 arquivos Java em `src/main/java` |
| Baseline SpotBugs | 373 achados, 44 tipos (5 High, 213 Medium, 155 Low) |
| Baseline PMD | 185 achados, 12 regras |
| Baseline CPD | 5 duplicações de 45 a 102 linhas |
| Baseline bad smells | 12 instâncias, 8 tipos (S01–S12) |
| Docker / Podman / SonarScanner CLI | ausentes |
| JDK 21 | `/usr/lib/jvm/java-21-openjdk-amd64` |
| JDK 17 | `/tmp/opencode/jdk17` |
| Maven | 3.9.16 (wrapper do projeto) |
| Disco livre | ~28 GB |
| RAM disponível | ~3,9 GB (mínimo recomendado: 4 GB; risco) |
| `vm.max_map_count` | 1.048.576 (adequado) |
| Porta 9000 | livre |
| Rede | `binaries.sonarsource.com` e Maven Central acessíveis |

## 2. Versões e artefatos

| Item | Versão/valor |
|---|---|
| SonarQube Community Build | `26.11.0.134175` |
| ZIP do servidor | 915.316.171 bytes |
| SHA-256 do ZIP | `bc18bf0f9faed6d27c9668a89ab86c84b22edeccb1050fbebb9d323bd506e7dc` |
| SonarScanner for Maven | `5.8.0.7211` |
| Profile Java | `Sonar way` padrão, sem ruleset customizado |
| Project key | `classgraph-es` |
| Project name | `ClassGraph 4.8.196 (ES)` |
| Project version | `4.8.196` |

Observação: a Community Build 26.11 não empacota por padrão as *advanced reliability rules* de Java. A ausência de um achado no Sonar não prova a ausência do problema; isso deve constar nas limitações do relatório.

## 3. Estimativa de tempo

A estimativa separa a **primeira execução** (inclui download, configuração do servidor e escrita dos scripts) da **reprodução** (scripts prontos, servidor e ZIP já em cache).

| Etapa | Primeira execução | Reprodução |
|---|---|---|
| 0. Estrutura e documentação | 5 min | 1 min |
| 1. Download, verificação e extração do servidor | 5–15 min | 0–1 min |
| 2. Subir o servidor e aguardar `UP` | 3–8 min | 2–4 min |
| 3. Criar token e configurar ambiente | 3–5 min | 1 min |
| 4. Compilar com JDK 17 | 2–5 min | 1–2 min |
| 5. Rodar a análise com JDK 21 | 3–8 min | 2–5 min |
| 6. Aguardar processamento e capturar quality gate | 1–3 min | 1–2 min |
| 7. Escrever/rodar o exportador da API | 15–25 min | 1–2 min |
| 8. Gerar relatório e resumos | 30–60 min | 5–10 min |
| 9. Comparação com SpotBugs/PMD/bad smells | 15–30 min | 5–10 min |
| 10. Verificação final e parada do servidor | 5 min | 2 min |
| **Total** | **~1h30–2h40** | **~20–40 min** |

O tempo do Sonar em si (subir, analisar e exportar) fica em torno de **10–20 minutos** na primeira execução. O restante é preparação, redação e comparação. Uma rede rápida reduz a etapa 1; uma máquina com pouca RAM pode aumentar as etapas 2 e 5.

## 4. Fases de execução

### Fase 0 — Estrutura e preservação

1. Criar `quality-reports/sonar/` e `quality-reports/sonar/raw/`.
2. Manter `quality-reports/comandos.sh` intacto; criar um script separado `quality-reports/sonar/comandos-sonar.sh`, porque o Sonar depende de servidor e token.
3. Registrar no `quality-reports/README.md` que a execução do Sonar é separada da pipeline offline de SpotBugs/PMD.
4. Não alterar `src/`, `pom.xml` nem os resultados já existentes.

### Fase 1 — Baixar e verificar o servidor

```bash
SQ=26.11.0.134175
curl -fL --retry 3 --retry-delay 5 \
  -o /tmp/opencode/sonarqube-$SQ.zip \
  https://binaries.sonarsource.com/Distribution/sonarqube/sonarqube-$SQ.zip

echo "bc18bf0f9faed6d27c9668a89ab86c84b22edeccb1050fbebb9d323bd506e7dc  /tmp/opencode/sonarqube-$SQ.zip" \
  | sha256sum -c -

unzip -q /tmp/opencode/sonarqube-$SQ.zip -d /tmp/opencode
```

Configurar em `/tmp/opencode/sonarqube-$SQ/conf/sonar.properties`:

- `sonar.web.host=127.0.0.1`
- `sonar.web.port=9000`
- banco H2 embutido (padrão para avaliação local)
- se a RAM estiver apertada, reduzir os heaps de web, compute engine e search, registrando os valores usados

O H2 embutido é adequado apenas para avaliação local; os dados ficam em `/tmp/opencode` e podem ser perdidos.

### Fase 2 — Subir o servidor

```bash
export JAVA_HOME=/usr/lib/jvm/java-21-openjdk-amd64
export PATH="$JAVA_HOME/bin:$PATH"

/tmp/opencode/sonarqube-$SQ/bin/linux-x86-64/sonar.sh start

for i in $(seq 1 60); do
  curl -sf http://localhost:9000/api/system/status | grep -q '"status":"UP"' && break
  sleep 5
done
```

Salvar `logs/sonar.log`, `web.log`, `ce.log` e `es.log` em `quality-reports/sonar/raw/`.

### Fase 3 — Criar o token

Na primeira execução:

1. Abrir `http://localhost:9000`.
2. Entrar com `admin/admin` e trocar a senha.
3. Criar um token chamado `classgraph-es`.
4. Exportar o token apenas em variável de ambiente:

```bash
read -rsp 'SONAR_TOKEN: ' SONAR_TOKEN
export SONAR_TOKEN
```

O script deve abortar se `SONAR_TOKEN` não estiver definido. O token não pode ir para arquivo, log ou repositório.

### Fase 4 — Compilar com JDK 17

O projeto exige JDK anterior ao 21 por causa do `maven-enforcer-plugin` (`<21>`):

```bash
export JAVA_HOME=/tmp/opencode/jdk17
export PATH="$JAVA_HOME/bin:$PATH"

./mvnw -B -DskipTests clean compile \
  | tee quality-reports/sonar/raw/compile.log
```

Confirmar que `target/classes` foi gerado.

### Fase 5 — Rodar a análise com JDK 21

O scanner 5.8.0.7211 exige Java 21; a compilação continua sendo feita com JDK 17.

```bash
export JAVA_HOME=/usr/lib/jvm/java-21-openjdk-amd64
export PATH="$JAVA_HOME/bin:$PATH"
export SONAR_HOST_URL=http://localhost:9000

./mvnw -B org.sonarsource.scanner.maven:sonar-maven-plugin:5.8.0.7211:sonar \
  -Dsonar.projectKey=classgraph-es \
  -Dsonar.projectName="ClassGraph 4.8.196 (ES)" \
  -Dsonar.projectVersion=4.8.196 \
  -Dsonar.sources=src/main/java \
  -Dsonar.tests= \
  -Dsonar.java.binaries=target/classes \
  -Dsonar.java.source=8 \
  -Dsonar.java.target=8 \
  -Dsonar.sourceEncoding=UTF-8 \
  -Dsonar.qualitygate.wait=false \
  2>&1 | tee quality-reports/sonar/raw/scanner.log
```

Conferir no log se os testes foram realmente excluídos. Se `-Dsonar.tests=` não funcionar, usar `-Dsonar.test.exclusions=**/*`.

Sem JaCoCo, as métricas de cobertura não estarão disponíveis; o relatório deve registrar isso como limitação.

### Fase 6 — Aguardar o processamento e capturar o quality gate

- Consultar `/api/ce/activity?component=classgraph-es` até a tarefa terminar com `SUCCESS`.
- Salvar `/api/qualitygates/project_status?projectKey=classgraph-es` em `raw/quality-gate.json`.

Como é a primeira análise, todo o código pode ser tratado como “new code”; o quality gate pode falhar por cobertura ou duplicação. Isso não invalida a análise: registrar o resultado e usar as métricas globais como critério.

### Fase 7 — Exportar os dados pela API

Criar `quality-reports/sonar/exportar-sonar.py` usando apenas a biblioteca padrão do Python:

- Ler `SONAR_TOKEN` e `SONAR_HOST_URL` do ambiente.
- Paginar `/api/issues/search` com `types=BUG,VULNERABILITY,CODE_SMELL,SECURITY_HOTSPOT`.
- Consultar `/api/hotspots/search` para security hotspots.
- Consultar `/api/measures/component` e `/api/measures/component_tree`.
- Consultar `/api/rules/search` para obter nomes das regras.
- Salvar JSON bruto em `raw/` e CSV normalizado.

Métricas mínimas a registrar:

- `ncloc`
- `bugs`
- `vulnerabilities`
- `code_smells`
- `security_hotspots`
- `duplicated_lines_density`
- `duplicated_blocks`
- `complexity`
- `cognitive_complexity`
- `sqale_index`
- `reliability_rating`
- `security_rating`
- `sqale_rating`

### Fase 8 — Relatórios e resumos

Gerar:

- `sonar/achados.csv`
- `sonar/resumo-por-regra.csv`
- `sonar/resumo-por-arquivo.csv`
- `sonar/medidas.csv`
- `sonar/relatorio-sonar.md`
- `chart-data/sonar-achados-por-tipo-severidade.csv`
- `chart-data/sonar-top-regras.csv`

Atualizar:

- `quality-reports/README.md` com índice, versões e resumo.
- `chart-data/README.md` com as novas fontes e sugestões de gráficos.

O `relatorio-sonar.md` deve conter:

1. Rastreabilidade: commit, branch, versão, data, JDK de build, JDK da análise, servidor, scanner, project key, profile e escopo.
2. Como reproduzir.
3. Totais por tipo (`BUG`, `VULNERABILITY`, `CODE_SMELL`, `SECURITY_HOTSPOT`) e por severidade.
4. Quality gate e medidas globais.
5. Regras mais frequentes e arquivos mais afetados.
6. Análise dos resultados agrupada em confiabilidade, segurança e manutenibilidade.
7. Comparação com SpotBugs, PMD, CPD e os 12 bad smells.
8. Limitações.
9. Conclusão.

### Fase 9 — Comparação cruzada

Mapear severidades para comparação:

| Sonar | Equivalente no relatório |
|---|---|
| `BLOCKER`, `CRITICAL` | High |
| `MAJOR` | Medium |
| `MINOR` | Low |
| `INFO` | Info |

Mapear tipos:

- `BUG` → correção/lógica
- `VULNERABILITY`, `SECURITY_HOTSPOT` → segurança
- `CODE_SMELL` → manutenibilidade

Comparar:

- SpotBugs (bytecode) × Sonar bugs e reliability rating.
- PMD (regras de estilo/erro) × Sonar code smells.
- CPD × duplicated lines/blocks do Sonar.
- CK (WMC/LOC/CBO) × complexidade cognitiva e complexidade do Sonar.
- Bad smells S01–S12 × achados Sonar correspondentes.

Não tratar as contagens como equivalentes diretas: as ferramentas usam regras, escopos e técnicas diferentes. A comparação deve ser por categoria e com verificação manual dos casos relevantes.

### Fase 10 — Verificação final e limpeza

```bash
cd /home/rafael/classgraph
git status --porcelain --untracked-files=all
git diff --exit-code -- src pom.xml
```

Critérios:

- `src/` e `pom.xml` inalterados.
- Apenas `quality-reports/` como novidade visível.
- Nenhum token, senha ou arquivo de servidor no repositório.
- Servidor parado ao final:

```bash
/tmp/opencode/sonarqube-$SQ/bin/linux-x86-64/sonar.sh stop
```

- Nenhum commit/push.

## 5. Saídas esperadas

```text
quality-reports/
  PLANO-SONAR.md
  sonar/
    comandos-sonar.sh
    exportar-sonar.py
    achados.csv
    resumo-por-regra.csv
    resumo-por-arquivo.csv
    medidas.csv
    relatorio-sonar.md
    raw/
      server-start.log
      scanner.log
      system-status.json
      quality-gate.json
      measures.json
      issues.json
      hotspots.json
      rules.json
  chart-data/
    sonar-achados-por-tipo-severidade.csv
    sonar-top-regras.csv
```

## 6. Critérios de aceite

- Servidor 26.11.0.134175 sobe com JDK 21 e a tarefa de análise termina com `SUCCESS`.
- `achados.csv` contém todos os issues exportados, com paginação completa.
- Pelo menos 10 medidas do Sonar registradas com valor e fonte.
- Relatório com totais, regras, arquivos, quality gate, comparação e limitações.
- Nenhum valor inventado; ausências marcadas como “não disponível”.
- `git diff --exit-code -- src pom.xml` passa.
- Nenhum segredo no repositório e nenhum commit/push.

## 7. Riscos e mitigações

| Risco | Mitigação |
|---|---|
| RAM disponível (3,9 GB) abaixo do recomendado (4 GB) | Fechar processos pesados; reduzir heaps de web/CE/search; se falhar, usar outra máquina ou SonarQube Cloud |
| Download de 915 MB falhar | `curl --retry`, verificar SHA-256 e registrar a tentativa |
| Servidor não subir ou demorar | Verificar `logs/`, porta 9000, `vm.max_map_count` e memória; aguardar até 5 minutos |
| Scanner rejeitar JDK 17 ou 21 | Compilar com JDK 17 e analisar com JDK 21; fallback: JDK 17 com auto-provisionamento ou SonarScanner CLI |
| Testes entrarem no escopo | `-Dsonar.tests=` ou `-Dsonar.test.exclusions=**/*`; conferir o log do scanner |
| Quality gate falhar na primeira análise | Registrar o resultado; não usar o gate como critério de aceite desta análise histórica |
| Community Build sem as advanced reliability rules de Java | Documentar como limitação; o conjunto completo exigiria SonarQube Cloud ou instalação manual do plugin |
| Token exposto | Manter apenas em `SONAR_TOKEN`; não passar em argumentos de linha de comando, não gravar em logs |
| H2 embutido é efêmero | Usar apenas para avaliação local; se precisar persistir, manter `data/` ou usar PostgreSQL |
| Resultado local sem link público | Fora do escopo confirmado; os relatórios e CSVs bastam para a entrega |

## 8. Observações de compatibilidade

- O build do projeto precisa continuar no JDK 17 porque o `maven-enforcer-plugin` rejeita JDK 21+ (`this-escape` com `-Werror`).
- O scanner roda separadamente no JDK 21; o goal `sonar:sonar` não executa o ciclo de vida do Maven, então o enforcer não deve bloquear.
- Se o goal do scanner for bloqueado pelo Maven, a alternativa é rodar o scanner com JDK 17 e deixar o auto-provisionamento baixar o JRE exigido, ou usar o SonarScanner CLI com JDK 21.
- O Sonar não vai gerar cobertura; as ratings de confiabilidade, segurança e manutenibilidade continuam válidas, mas o quality gate de cobertura ficará sem dados.
