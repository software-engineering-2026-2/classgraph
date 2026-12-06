#!/usr/bin/env bash
# Reproduz a análise de qualidade do ClassGraph sem alterar src/ nem pom.xml.
# Uso (a partir da raiz do repositório): bash quality-reports/comandos.sh
set -uo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
QR=quality-reports
TOOLS=/tmp/opencode
mkdir -p "$TOOLS" $QR/{metrics/raw,spotbugs/raw,pmd/raw,bad-smells,chart-data}

export JAVA_HOME="${JAVA_HOME_17:-$TOOLS/jdk17}"
export PATH="$JAVA_HOME/bin:$PATH"
java -version 2>&1 | tee $QR/metrics/raw/java-version.log

# --- CK 0.7.0 ---------------------------------------------------------------
CK_JAR="$TOOLS/ck-0.7.0.jar"
if [ ! -s "$CK_JAR" ]; then
  curl -fL -o "$CK_JAR" \
    https://repo1.maven.org/maven2/com/github/mauricioaniche/ck/0.7.0/ck-0.7.0-jar-with-dependencies.jar \
    || echo "AVISO: download do CK falhou" | tee $QR/metrics/raw/ck.log
fi
if [ -s "$CK_JAR" ]; then
  java -jar "$CK_JAR" src/main/java false 0 false $QR/metrics/raw/ \
    > $QR/metrics/raw/ck.log 2>&1 || echo "AVISO: CK falhou" >> $QR/metrics/raw/ck.log
  # CK grava os CSVs com o prefixo informado (diretório + nome)
  for f in class method; do
    [ -f "$QR/metrics/raw/$f.csv" ] || { [ -f "$QR/metrics/raw/raw$f.csv" ] && mv "$QR/metrics/raw/raw$f.csv" "$QR/metrics/raw/$f.csv"; }
  done
  rm -f $QR/metrics/raw/field.csv $QR/metrics/raw/variable.csv \
        $QR/metrics/raw/rawfield.csv $QR/metrics/raw/rawvariable.csv
fi

# --- cloc -------------------------------------------------------------------
CLOC="$TOOLS/cloc"; [ -x "$CLOC" ] || CLOC="$(command -v cloc || true)"
if [ -n "$CLOC" ]; then
  "$CLOC" --csv --by-file src/main/java > $QR/metrics/raw/cloc-by-file.csv 2> $QR/metrics/raw/cloc.log
  "$CLOC" --version >> $QR/metrics/raw/cloc.log
else
  echo "cloc não disponível" > $QR/metrics/raw/cloc.log
fi

# --- Compilação ---------------------------------------------------------------
./mvnw -B -DskipTests compile > $QR/spotbugs/raw/compile.log 2>&1 \
  || echo "AVISO: compilação falhou" >> $QR/spotbugs/raw/compile.log

# --- SpotBugs -----------------------------------------------------------------
./mvnw -B com.github.spotbugs:spotbugs-maven-plugin:4.10.5.0:spotbugs \
  -Dspotbugs.effort=Max -Dspotbugs.threshold=Low \
  -Dspotbugs.xmlOutput=true -Dspotbugs.htmlOutput=true \
  -Dspotbugs.failOnError=false > $QR/spotbugs/raw/spotbugs.log 2>&1
[ -f target/spotbugsXml.xml ] && cp target/spotbugsXml.xml $QR/spotbugs/raw/
# O plugin grava o HTML em target/reports/ (versões antigas: target/)
for h in target/reports/spotbugs.html target/spotbugs.html; do
  [ -f "$h" ] && { cp "$h" $QR/spotbugs/raw/spotbugs.html; break; }
done

# --- PMD ----------------------------------------------------------------------
./mvnw -B org.apache.maven.plugins:maven-pmd-plugin:3.28.0:pmd \
  -Dformat=xml -DlinkXRef=false -DminimumPriority=5 > $QR/pmd/raw/pmd-xml.log 2>&1
[ -f target/pmd.xml ] && cp target/pmd.xml $QR/pmd/raw/
./mvnw -B org.apache.maven.plugins:maven-pmd-plugin:3.28.0:pmd \
  -Dformat=html -DlinkXRef=false -DminimumPriority=5 > $QR/pmd/raw/pmd-html.log 2>&1
for h in target/reports/pmd.html target/pmd.html target/site/pmd.html; do
  [ -f "$h" ] && { cp "$h" $QR/pmd/raw/pmd.html; break; }
done
# CPD (opcional)
./mvnw -B org.apache.maven.plugins:maven-pmd-plugin:3.28.0:cpd \
  -Dformat=xml -DlinkXRef=false > $QR/pmd/raw/cpd.log 2>&1 \
  && [ -f target/cpd.xml ] && cp target/cpd.xml $QR/pmd/raw/
[ -f target/reports/cpd.html ] && cp target/reports/cpd.html $QR/pmd/raw/

# --- Resumos ------------------------------------------------------------------
python3 $QR/gerar-resumos.py | tee $QR/metrics/raw/gerar-resumos.log

# --- Limpeza e verificação ----------------------------------------------------
rm -rf target
git status --porcelain --untracked-files=all
git diff --exit-code --stat -- src pom.xml && echo "OK: src/ e pom.xml inalterados"
git log -1 --oneline
