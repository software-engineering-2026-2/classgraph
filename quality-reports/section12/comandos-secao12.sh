#!/usr/bin/env bash
# Reproduz as medições da Seção 12 (antes/depois) sem alterar src/ nem pom.xml.
#
# Uso:
#   bash quality-reports/section12/comandos-secao12.sh \
#     --repo <worktree-ou-clone-com-src-e-pom> \
#     --out  <diretorio-de-saida>
#
# Exemplo "depois":
#   bash quality-reports/section12/comandos-secao12.sh \
#     --repo ../classgraph-code \
#     --out  quality-reports/section12/depois
#
# O script não roda o plugin Eclipse Metrics (rerun produção-only é externo).
set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
TOOLS="${TOOLS:-/tmp/opencode}"
JDK17="${JDK17:-$TOOLS/jdk17}"
JDK21="${JDK21:-/usr/lib/jvm/java-21-openjdk-amd64}"
REPO=""
OUT=""
LABEL="AUTOMATICO"
RUN_TESTS=1
RUN_CK=1
RUN_CLOC=1
RUN_CHECKSTYLE=1
RUN_PMD=1
RUN_SPOTBUGS=1

usage() {
  cat <<'EOF'
Uso: comandos-secao12.sh --repo <repo> --out <dir> [opções]

Obrigatórios:
  --repo <dir>        worktree/clone com src/ e pom.xml
  --out  <dir>        diretório de saída (não use section12/antes)

Opções:
  --tools <dir>       diretório das ferramentas (default: /tmp/opencode)
  --jdk17 <dir>       JDK 17 para build/testes (default: /tmp/opencode/jdk17)
  --jdk21 <dir>       JDK 21 para Checkstyle (default: /usr/lib/jvm/java-21-openjdk-amd64)
  --skip-tests        não roda a suíte de testes
  --skip-ck           não roda o CK
  --skip-cloc         não roda o cloc
  --skip-checkstyle   não roda o Checkstyle
  --skip-pmd          não roda PMD/CPD
  --skip-spotbugs     não roda SpotBugs
  --label <texto>     rótulo dos resumos (default: AUTOMATICO)
  -h, --help          mostra esta ajuda
EOF
}

while [ $# -gt 0 ]; do
  case "$1" in
    --repo) REPO="$2"; shift 2 ;;
    --out) OUT="$2"; shift 2 ;;
    --tools) TOOLS="$2"; shift 2 ;;
    --jdk17) JDK17="$2"; shift 2 ;;
    --jdk21) JDK21="$2"; shift 2 ;;
    --skip-tests) RUN_TESTS=0; shift ;;
    --skip-ck) RUN_CK=0; shift ;;
    --skip-cloc) RUN_CLOC=0; shift ;;
    --skip-checkstyle) RUN_CHECKSTYLE=0; shift ;;
    --skip-pmd) RUN_PMD=0; shift ;;
    --skip-spotbugs) RUN_SPOTBUGS=0; shift ;;
    --label) LABEL="$2"; shift 2 ;;
    -h|--help) usage; exit 0 ;;
    *) echo "ERRO: argumento desconhecido: $1" >&2; usage >&2; exit 2 ;;
  esac
done

if [ -z "$REPO" ] || [ -z "$OUT" ]; then
  echo "ERRO: --repo e --out são obrigatórios." >&2
  usage >&2
  exit 2
fi

REPO="$(cd "$REPO" && pwd)"
mkdir -p "$OUT"
OUT="$(cd "$OUT" && pwd)"

case "$OUT" in
  */section12/antes) echo "ERRO: não sobrescreva o baseline em section12/antes." >&2; exit 2 ;;
esac

[ -f "$REPO/pom.xml" ] || { echo "ERRO: pom.xml não encontrado em $REPO" >&2; exit 1; }
[ -d "$REPO/src/main/java" ] || { echo "ERRO: src/main/java não encontrado em $REPO" >&2; exit 1; }
[ -d "$JDK17" ] || { echo "ERRO: JDK 17 não encontrado em $JDK17" >&2; exit 1; }

mkdir -p "$OUT"/{comportamento,ck,cloc,checkstyle,pmd,spotbugs,metrics}

export JAVA_HOME="$JDK17"
export PATH="$JAVA_HOME/bin:$PATH"

MVN="$REPO/mvnw"
if [ ! -x "$MVN" ]; then
  MVN="$(command -v mvn || true)"
fi
[ -n "$MVN" ] || { echo "ERRO: Maven não encontrado (mvnw ou mvn)." >&2; exit 1; }

{
  echo "== data (UTC) =="; date -u +"%Y-%m-%dT%H:%M:%SZ"
  echo "== repo =="; echo "$REPO"
  echo "== commit =="; git -C "$REPO" rev-parse HEAD 2>/dev/null || echo "(não é git)"
  echo "== branch =="; git -C "$REPO" branch --show-current 2>/dev/null || true
  echo "== java =="; java -version 2>&1
  echo "== maven =="; "$MVN" -v 2>&1
  echo "== out =="; echo "$OUT"
} > "$OUT/comportamento/ambiente.log" 2>&1

echo "[1/8] compilando..."
( cd "$REPO" && "$MVN" -B -DskipTests compile ) > "$OUT/comportamento/compile.log" 2>&1
echo "EXIT=$?" >> "$OUT/comportamento/compile.log"

if [ "$RUN_TESTS" = 1 ]; then
  echo "[2/8] suíte completa..."
  ( cd "$REPO" && "$MVN" -B test ) > "$OUT/comportamento/test.log" 2>&1
  echo "EXIT=$?" >> "$OUT/comportamento/test.log"
  echo "[3/8] testes direcionados..."
  ( cd "$REPO" && "$MVN" -B -Dtest=ClasspathOrderTest,ClasspathFinderTest,ClassLoaderFinderOrderTest,ClasspathOrderEquinoxSystemBundlesTest test ) \
    > "$OUT/comportamento/testes-direcionados.log" 2>&1
  echo "EXIT=$?" >> "$OUT/comportamento/testes-direcionados.log"
else
  echo "AVISO: testes ignorados (--skip-tests)." > "$OUT/comportamento/test.log"
  cp "$OUT/comportamento/test.log" "$OUT/comportamento/testes-direcionados.log"
fi

if [ "$RUN_CK" = 1 ]; then
  echo "[4/8] CK..."
  CK_JAR="$TOOLS/ck-0.7.0.jar"
  if [ ! -s "$CK_JAR" ]; then
    mkdir -p "$TOOLS"
    curl -fL -o "$CK_JAR" \
      https://repo1.maven.org/maven2/com/github/mauricioaniche/ck/0.7.0/ck-0.7.0-jar-with-dependencies.jar \
      > "$OUT/ck/ck.log" 2>&1 || echo "AVISO: download do CK falhou" >> "$OUT/ck/ck.log"
  fi
  if [ -s "$CK_JAR" ]; then
    ( cd "$REPO" && java -jar "$CK_JAR" src/main/java false 0 false "$OUT/ck/" ) \
      >> "$OUT/ck/ck.log" 2>&1 || echo "AVISO: CK falhou" >> "$OUT/ck/ck.log"
    for f in class method; do
      if [ ! -f "$OUT/ck/$f.csv" ] && [ -f "$OUT/ck/raw$f.csv" ]; then
        mv "$OUT/ck/raw$f.csv" "$OUT/ck/$f.csv"
      fi
    done
    rm -f "$OUT/ck/field.csv" "$OUT/ck/variable.csv" \
          "$OUT/ck/rawfield.csv" "$OUT/ck/rawvariable.csv"
  else
    echo "AVISO: CK indisponível." > "$OUT/ck/ck.log"
  fi
else
  echo "AVISO: CK ignorado (--skip-ck)." > "$OUT/ck/ck.log"
fi

if [ "$RUN_CLOC" = 1 ]; then
  echo "[5/8] cloc..."
  CLOC="$TOOLS/cloc"
  if [ ! -x "$CLOC" ]; then
    mkdir -p "$TOOLS"
    curl -fL -o "$CLOC" \
      https://github.com/AlDanial/cloc/releases/download/v2.12/cloc-2.12.pl \
      >> "$OUT/cloc/cloc.log" 2>&1 && chmod +x "$CLOC" || true
  fi
  if [ ! -x "$CLOC" ]; then
    CLOC="$(command -v cloc || true)"
  fi
  if [ -n "$CLOC" ]; then
    "$CLOC" --version > "$OUT/cloc/cloc.log" 2>&1
    "$CLOC" "$REPO/src/main/java" > "$OUT/cloc/cloc-main.txt" 2>> "$OUT/cloc/cloc.log"
    "$CLOC" --csv "$REPO/src/main/java" > "$OUT/cloc/cloc-summary.csv" 2>> "$OUT/cloc/cloc.log"
    "$CLOC" --csv --by-file "$REPO/src/main/java" > "$OUT/cloc/cloc-by-file.csv" 2>> "$OUT/cloc/cloc.log"
  else
    echo "AVISO: cloc indisponível." > "$OUT/cloc/cloc.log"
  fi
else
  echo "AVISO: cloc ignorado (--skip-cloc)." > "$OUT/cloc/cloc.log"
fi

if [ "$RUN_CHECKSTYLE" = 1 ]; then
  echo "[6/8] Checkstyle (JDK 21)..."
  RUNNER="$SCRIPT_DIR/scripts/checkstyle/pom.xml"
  if [ -f "$RUNNER" ] && [ -d "$JDK21" ]; then
    ( cd "$SCRIPT_DIR/scripts/checkstyle" && \
      env JAVA_HOME="$JDK21" PATH="$JDK21/bin:$PATH" \
      "$MVN" -B -f "$RUNNER" checkstyle:checkstyle \
        -Dclassgraph.src="$REPO/src/main/java" -Dout.dir="$OUT/checkstyle" ) \
      > "$OUT/checkstyle/checkstyle.log" 2>&1
    echo "EXIT=$?" >> "$OUT/checkstyle/checkstyle.log"
    if [ -f "$OUT/checkstyle/checkstyle-result.xml" ]; then
      python3 "$SCRIPT_DIR/scripts/checkstyle/resumo.py" \
        --xml "$OUT/checkstyle/checkstyle-result.xml" \
        --repo "$REPO" --out "$OUT/checkstyle" --label "$LABEL" \
        >> "$OUT/checkstyle/checkstyle.log" 2>&1 || echo "AVISO: resumo do Checkstyle falhou" >> "$OUT/checkstyle/checkstyle.log"
    fi
    rm -rf "$OUT/checkstyle"/{css,fonts,images,img,js}
  else
    echo "AVISO: runner/JDK 21 indisponível; Checkstyle ignorado." > "$OUT/checkstyle/checkstyle.log"
  fi
else
  echo "AVISO: Checkstyle ignorado (--skip-checkstyle)." > "$OUT/checkstyle/checkstyle.log"
fi

if [ "$RUN_PMD" = 1 ]; then
  echo "[7/8] PMD/CPD..."
  ( cd "$REPO" && "$MVN" -B org.apache.maven.plugins:maven-pmd-plugin:3.28.0:pmd \
      -Dformat=xml -DlinkXRef=false -DminimumPriority=5 ) > "$OUT/pmd/pmd-xml.log" 2>&1
  echo "EXIT=$?" >> "$OUT/pmd/pmd-xml.log"
  [ -f "$REPO/target/pmd.xml" ] && cp "$REPO/target/pmd.xml" "$OUT/pmd/pmd.xml"
  ( cd "$REPO" && "$MVN" -B org.apache.maven.plugins:maven-pmd-plugin:3.28.0:pmd \
      -Dformat=html -DlinkXRef=false -DminimumPriority=5 ) > "$OUT/pmd/pmd-html.log" 2>&1
  echo "EXIT=$?" >> "$OUT/pmd/pmd-html.log"
  for h in "$REPO/target/reports/pmd.html" "$REPO/target/pmd.html" "$REPO/target/site/pmd.html"; do
    [ -f "$h" ] && cp "$h" "$OUT/pmd/pmd.html" && break
  done
  ( cd "$REPO" && "$MVN" -B org.apache.maven.plugins:maven-pmd-plugin:3.28.0:cpd \
      -Dformat=xml -DlinkXRef=false ) > "$OUT/pmd/cpd.log" 2>&1
  echo "EXIT=$?" >> "$OUT/pmd/cpd.log"
  [ -f "$REPO/target/cpd.xml" ] && cp "$REPO/target/cpd.xml" "$OUT/pmd/cpd.xml"
  [ -f "$REPO/target/reports/cpd.html" ] && cp "$REPO/target/reports/cpd.html" "$OUT/pmd/cpd.html"
else
  echo "AVISO: PMD/CPD ignorados (--skip-pmd)." > "$OUT/pmd/pmd-xml.log"
fi

if [ "$RUN_SPOTBUGS" = 1 ]; then
  echo "[8/8] SpotBugs..."
  ( cd "$REPO" && "$MVN" -B com.github.spotbugs:spotbugs-maven-plugin:4.10.5.0:spotbugs \
      -Dspotbugs.effort=Max -Dspotbugs.threshold=Low \
      -Dspotbugs.xmlOutput=true -Dspotbugs.htmlOutput=true \
      -Dspotbugs.failOnError=false ) > "$OUT/spotbugs/spotbugs.log" 2>&1
  echo "EXIT=$?" >> "$OUT/spotbugs/spotbugs.log"
  [ -f "$REPO/target/spotbugsXml.xml" ] && cp "$REPO/target/spotbugsXml.xml" "$OUT/spotbugs/spotbugsXml.xml"
  for h in "$REPO/target/reports/spotbugs.html" "$REPO/target/spotbugs.html"; do
    [ -f "$h" ] && cp "$h" "$OUT/spotbugs/spotbugs.html" && break
  done
else
  echo "AVISO: SpotBugs ignorado (--skip-spotbugs)." > "$OUT/spotbugs/spotbugs.log"
fi

if [ -f "$SCRIPT_DIR/scripts/resumo_ferramentas.py" ]; then
  echo "Gerando resumos (PMD/SpotBugs/CK/comportamento)..."
  python3 "$SCRIPT_DIR/scripts/resumo_ferramentas.py" all \
    --repo "$REPO" --out "$OUT" --label "$LABEL" \
    >> "$OUT/resumo.log" 2>&1 || echo "AVISO: resumo automático falhou" >> "$OUT/resumo.log"
fi

echo "Concluído. Saída em: $OUT"
echo "Métricas do Eclipse Metrics: rerun produção-only externo (pendente)."
echo "Resumos: $OUT/{pmd,spotbugs,ck,comportamento}/resumo.txt; Checkstyle: $OUT/checkstyle/resumo.txt."
