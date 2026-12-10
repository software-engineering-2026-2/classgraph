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
import re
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


def find_target_method_range(source_path):
    lines = source_path.read_text(encoding="utf-8", errors="replace").splitlines()
    signature = None
    for i, line in enumerate(lines):
        if re.search(r"\baddClasspathEntry\s*\(", line) and "final Object pathElement" in line:
            signature_window = "\n".join(lines[i : i + 4])
            if "final ScanSpec scanSpec" in signature_window and "final LogNode log" in signature_window:
                signature = i
                break
    if signature is None:
        return 377, 606

    depth = 0
    started = False
    in_block_comment = False
    in_string = False
    in_char = False
    escape = False
    for i in range(signature, len(lines)):
        line = lines[i]
        in_line_comment = False
        j = 0
        while j < len(line):
            ch = line[j]
            nxt = line[j + 1] if j + 1 < len(line) else ""
            if in_block_comment:
                if ch == "*" and nxt == "/":
                    in_block_comment = False
                    j += 2
                    continue
                j += 1
                continue
            if in_line_comment:
                break
            if in_string:
                if escape:
                    escape = False
                elif ch == "\\":
                    escape = True
                elif ch == '"':
                    in_string = False
                j += 1
                continue
            if in_char:
                if escape:
                    escape = False
                elif ch == "\\":
                    escape = True
                elif ch == "'":
                    in_char = False
                j += 1
                continue
            if ch == "/" and nxt == "/":
                in_line_comment = True
                break
            if ch == "/" and nxt == "*":
                in_block_comment = True
                j += 2
                continue
            if ch == '"':
                in_string = True
                j += 1
                continue
            if ch == "'":
                in_char = True
                j += 1
                continue
            if ch == "{":
                depth += 1
                started = True
            elif ch == "}":
                depth -= 1
                if started and depth == 0:
                    return signature + 1, i + 1
            j += 1
    return signature + 1, len(lines)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--xml", required=True)
    parser.add_argument("--repo", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--label", default="AUTOMATICO")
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
    target_start, target_end = find_target_method_range(repo / target_file)
    target_records = [
        r
        for r in records
        if r["file"].replace("\\", "/") == target_file
        and target_start <= r["line"] <= target_end
    ]
    target_all = [r for r in records if r["file"].replace("\\", "/") == target_file]

    lines = []
    lines.append(f"SECAO 12 - CHECKSTYLE - {args.label}")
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
    lines.append(
        f"5. ALVO: ClasspathOrder.addClasspathEntry (linhas {target_start}-{target_end})"
    )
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
