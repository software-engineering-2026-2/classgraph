#!/usr/bin/env python3
"""Resume o XML do Checkstyle do baseline da Secao 12.

Uso:
    python3 resumo.py --xml <checkstyle-result.xml> --repo <raiz-do-repo> --out <dir-de-saida>

Gera:
    <out>/resumo.txt
    <out>/checkstyle-warnings.csv
"""
import argparse
import csv
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

CONFIGURED_RULES = [
    "LineLength",
    "FileTabCharacter",
    "NewlineAtEndOfFile",
    "FileLength",
    "MethodLength",
    "ParameterNumber",
    "ExecutableStatementCount",
    "AnonInnerLength",
    "JavaNCSS",
    "CyclomaticComplexity",
    "NPathComplexity",
    "BooleanExpressionComplexity",
    "NestedIfDepth",
    "NestedTryDepth",
    "ClassFanOutComplexity",
    "ClassDataAbstractionCoupling",
    "AvoidStarImport",
    "RedundantImport",
    "UnusedImports",
    "NeedBraces",
    "EmptyStatement",
    "EqualsHashCode",
    "StringLiteralEquality",
    "MultipleVariableDeclarations",
    "OneStatementPerLine",
    "FallThrough",
    "PackageName",
    "TypeName",
    "MethodName",
    "ConstantName",
    "StaticVariableName",
    "MemberName",
    "LocalVariableName",
    "ParameterName",
]


def rule_from_source(source):
    simple = (source or "").rsplit(".", 1)[-1]
    if simple.endswith("Check"):
        simple = simple[:-5]
    return simple or "Unknown"


def fmt_int(value):
    return f"{value:,}".replace(",", ".")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--xml", required=True)
    parser.add_argument("--repo", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    xml_path = Path(args.xml).resolve()
    repo = Path(args.repo).resolve()
    out_dir = Path(args.out).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    root = ET.parse(xml_path).getroot()
    version = root.get("version", "")

    records = []
    for file_node in root.findall("file"):
        raw_name = file_node.get("name", "")
        abs_path = Path(raw_name)
        try:
            rel_path = abs_path.resolve().relative_to(repo)
        except ValueError:
            rel_path = Path(raw_name)
        for error in file_node.findall("error"):
            records.append(
                {
                    "file": str(rel_path),
                    "abs_file": str(abs_path),
                    "line": int(error.get("line", "0")),
                    "column": int(error.get("column", "0")),
                    "severity": error.get("severity", ""),
                    "message": error.get("message", ""),
                    "source": error.get("source", ""),
                    "rule": rule_from_source(error.get("source", "")),
                }
            )

    by_severity = Counter(r["severity"] for r in records)
    by_rule = Counter(r["rule"] for r in records)
    by_file = Counter(r["file"] for r in records)
    files_with_warnings = len(by_file)

    csv_path = out_dir / "checkstyle-warnings.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["arquivo", "linha", "coluna", "severidade", "regra", "mensagem"],
        )
        writer.writeheader()
        for r in sorted(records, key=lambda x: (x["file"], x["line"], x["column"], x["rule"])):
            writer.writerow(
                {
                    "arquivo": r["file"],
                    "linha": r["line"],
                    "coluna": r["column"],
                    "severidade": r["severity"],
                    "regra": r["rule"],
                    "mensagem": r["message"],
                }
            )

    target_file = "src/main/java/nonapi/io/github/classgraph/classpath/ClasspathOrder.java"
    target_start, target_end = 377, 606
    target_records = [
        r
        for r in records
        if r["file"].replace("\\", "/") == target_file
        and target_start <= r["line"] <= target_end
    ]
    target_all = [r for r in records if r["file"].replace("\\", "/") == target_file]

    lines = []
    lines.append("SECAO 12 - CHECKSTYLE - BASELINE CLASSGRAPH 4.8.196")
    lines.append("=" * 72)
    lines.append(f"XML analisado: {xml_path}")
    lines.append(f"Versao do Checkstyle no XML: {version}")
    lines.append("")
    lines.append("1. TOTAIS")
    lines.append("-" * 72)
    lines.append(f"Total de avisos (warning): {by_severity.get('warning', 0)}")
    lines.append(f"Total de erros (error): {by_severity.get('error', 0)}")
    lines.append(f"Total de informacoes (info): {by_severity.get('info', 0)}")
    lines.append(f"Total geral de violacoes: {len(records)}")
    lines.append("")
    lines.append("2. ARQUIVOS E FONTES")
    lines.append("-" * 72)
    lines.append(f"Entradas <file> no XML: {len(root.findall('file'))}")
    lines.append(f"Arquivos com pelo menos um aviso: {files_with_warnings}")
    lines.append("")
    lines.append("3. AVISOS POR REGRA")
    lines.append("-" * 72)
    for rule in CONFIGURED_RULES:
        count = by_rule.get(rule, 0)
        if count:
            lines.append(f"{rule:34} {fmt_int(count)}")
    zero_rules = [rule for rule in CONFIGURED_RULES if by_rule.get(rule, 0) == 0]
    if zero_rules:
        lines.append("")
        lines.append("Regras configuradas com zero avisos:")
        lines.append(", ".join(zero_rules))
    lines.append("")
    lines.append("4. TOP 15 ARQUIVOS COM MAIS AVISOS")
    lines.append("-" * 72)
    for file, count in by_file.most_common(15):
        lines.append(f"{fmt_int(count):>6}  {file}")
    lines.append("")
    lines.append("5. ALVO: ClasspathOrder.addClasspathEntry (linhas 377-606)")
    lines.append("-" * 72)
    lines.append(f"Avisos no arquivo ClasspathOrder.java: {len(target_all)}")
    lines.append(f"Avisos dentro do metodo alvo: {len(target_records)}")
    for r in sorted(target_records, key=lambda x: (x["line"], x["rule"])):
        lines.append(f"  linha {r['line']:>4}  {r['rule']:28} {r['message']}")
    lines.append("")
    lines.append("6. OUTROS AVISOS NO ARQUIVO ALVO")
    lines.append("-" * 72)
    for r in sorted(
        [x for x in target_all if x not in target_records],
        key=lambda x: (x["line"], x["rule"]),
    ):
        lines.append(f"  linha {r['line']:>4}  {r['rule']:28} {r['message']}")
    lines.append("")
    lines.append("Arquivos gerados:")
    lines.append(f"  {csv_path}")

    (out_dir / "resumo.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
