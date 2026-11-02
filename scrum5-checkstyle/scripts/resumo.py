#!/usr/bin/env python3
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
REPO = BASE.parent
SRC_ROOT = REPO / "src" / "main" / "java"
XML_PATH = BASE / "reports" / "checkstyle" / "checkstyle-result.xml"
OUT_PATH = BASE / "resumo.txt"
SNIPPETS_DIR = BASE / "trechos"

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

FOCUS_METHOD_RULES = ["MethodLength", "ParameterNumber", "NestedIfDepth"]
FOCUS_PLAIN_RULES = [
    "ClassFanOutComplexity",
    "ClassDataAbstractionCoupling",
    "ConstantName",
]


def rule_from_source(source):
    simple = (source or "").rsplit(".", 1)[-1]
    if simple.endswith("Check"):
        simple = simple[:-5]
    return simple or "Unknown"


def fmt_int(value):
    return f"{value:,}".replace(",", ".")


def load_xml():
    root = ET.parse(XML_PATH).getroot()
    version = root.get("version")
    if version != "14.3.0":
        raise SystemExit(
            f"ERRO: versao do Checkstyle no XML e {version!r}, esperada 14.3.0."
        )

    records = []
    for file_node in root.findall("file"):
        raw_name = file_node.get("name")
        abs_path = Path(raw_name)
        try:
            rel_path = abs_path.resolve().relative_to(REPO.resolve())
        except ValueError:
            rel_path = Path(os.path.relpath(abs_path, REPO))

        errors = []
        for error in file_node.findall("error"):
            message = error.get("message", "")
            source = error.get("source", "")
            errors.append(
                {
                    "line": int(error.get("line", "0")),
                    "column": int(error.get("column", "0")),
                    "severity": error.get("severity", ""),
                    "message": message,
                    "source": source,
                    "rule": rule_from_source(source),
                }
            )
        records.append({"path": rel_path, "abs_path": abs_path.resolve(), "errors": errors})
    return version, records


def source_stats(java_files):
    stats = {}
    total_lines = 0
    non_empty_lines = 0
    for path in java_files:
        text = path.read_text(encoding="utf-8", errors="replace")
        lines = text.splitlines()
        non_empty = sum(1 for line in lines if line.strip())
        total_lines += len(lines)
        non_empty_lines += non_empty
        stats[path.resolve()] = {
            "rel": path.relative_to(REPO),
            "total": len(lines),
            "non_empty": non_empty,
        }
    return stats, total_lines, non_empty_lines


def ensure_method_locator():
    source = BASE / "scripts" / "MethodLocator.java"
    classes = BASE / "scripts" / "classes"
    target = classes / "MethodLocator.class"
    if not target.exists() or target.stat().st_mtime < source.stat().st_mtime:
        classes.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            ["javac", "-d", str(classes), str(source)],
            cwd=REPO,
            check=True,
            text=True,
            capture_output=True,
        )
    return classes


def java_methods(java_files):
    classes = ensure_method_locator()
    command = [
        "java",
        "-cp",
        str(classes),
        "MethodLocator",
    ] + [str(path) for path in java_files]
    result = subprocess.run(
        command,
        cwd=REPO,
        check=True,
        text=True,
        capture_output=True,
    )

    methods = defaultdict(list)
    for raw_line in result.stdout.splitlines():
        parts = raw_line.split("\t")
        if len(parts) < 7:
            continue
        path = Path(parts[0]).resolve()
        line = int(parts[1])
        end = int(parts[2])
        kind = parts[3]
        if kind not in ("method", "constructor", "annotation-member"):
            continue
        methods[path].append(
            {
                "line": line,
                "end": max(line, end),
                "name": parts[4],
                "scope": parts[5],
                "signature": parts[6],
            }
        )

    for path, items in methods.items():
        items.sort(key=lambda item: (item["line"], item["end"]))
    return methods


def find_method(methods, path, line):
    candidates = [
        item
        for item in methods.get(path, [])
        if item["line"] <= line <= item["end"]
    ]
    if not candidates:
        return None
    return min(candidates, key=lambda item: (item["end"] - item["line"], item["line"]))


def build_method_info(methods, path, line):
    method = find_method(methods, path, line)
    if method is None:
        return None
    return {
        "file": path,
        "line": method["line"],
        "end": method["end"],
        "name": method["name"],
        "signature": method["signature"],
        "scope": method["scope"],
    }


def parse_metric_value(message):
    match = re.search(r"Complexity is ([\d,]+) \(max allowed is [\d,]+\)", message, re.I)
    if match:
        return int(match.group(1).replace(",", ""))
    return None


def write_snippets(method_refs):
    if SNIPPETS_DIR.exists():
        for old in SNIPPETS_DIR.glob("*.txt"):
            old.unlink()
    else:
        SNIPPETS_DIR.mkdir(parents=True, exist_ok=True)

    for key, refs in sorted(
        method_refs.items(), key=lambda item: (item[0][0].as_posix(), item[0][1])
    ):
        path, line, end, name, signature, scope = key
        info = {
            "file": path,
            "line": line,
            "end": end,
            "name": name,
            "signature": signature,
            "scope": scope,
        }
        rel = info["file"].relative_to(REPO)
        base_name = rel.as_posix().replace("/", "__")
        filename = f"{base_name}_L{info['line']}.txt"
        out_path = SNIPPETS_DIR / filename

        lines = info["file"].read_text(encoding="utf-8", errors="replace").splitlines()
        method_length = info["end"] - info["line"] + 1
        include_end = min(info["end"], info["line"] + 39)
        body = lines[info["line"] - 1 : include_end]
        truncated = method_length > 40

        header = [
            f"Arquivo: {rel.as_posix()}",
            f"Escopo: {info['scope'] or '-'}",
            f"Metodo: {info['name']}",
            f"Assinatura: {info['signature']}",
            f"Declaracao: linha {info['line']}; fim: linha {info['end']}; total: {method_length} linhas",
            "Referencias no XML:",
        ]
        for ref in refs:
            header.append(
                f"  - linha {ref['line']} [{ref['rule']}]: {ref['message']}"
            )
        if truncated:
            header.append(
                f"Trecho: primeiras 40 linhas do metodo (metodo tem {method_length} linhas)."
            )
        else:
            header.append(f"Trecho: metodo completo ({method_length} linhas).")
        header.append("")

        out_path.write_text("\n".join(header + body) + "\n", encoding="utf-8")


def main():
    if not XML_PATH.exists():
        raise SystemExit(f"ERRO: XML nao encontrado em {XML_PATH}")

    version, records = load_xml()
    java_files = sorted(SRC_ROOT.rglob("*.java"))
    stats, total_lines, non_empty_lines = source_stats(java_files)

    file_entries = len(records)
    files_with_warnings = sum(1 for record in records if record["errors"])
    all_errors = [error for record in records for error in record["errors"]]
    severity_counts = Counter(error["severity"] for error in all_errors)
    rule_counts = Counter(error["rule"] for error in all_errors)

    module_info_in_scope = [path for path in java_files if path.name == "module-info.java"]
    module_info_all = sorted(
        path
        for path in REPO.rglob("module-info.java")
        if ".git" not in path.parts
    )
    module_info_outside = [
        path for path in module_info_all if SRC_ROOT not in path.parents
    ]

    package_stats = defaultdict(lambda: {"files": 0, "non_empty": 0, "warnings": 0})
    for path in java_files:
        directory = path.parent.relative_to(SRC_ROOT).as_posix()
        package_stats[directory]["files"] += 1
        package_stats[directory]["non_empty"] += stats[path.resolve()]["non_empty"]
    for record in records:
        try:
            directory = record["abs_path"].parent.relative_to(SRC_ROOT).as_posix()
        except ValueError:
            continue
        package_stats[directory]["warnings"] += len(record["errors"])

    file_rank = sorted(
        ((record["path"].as_posix(), len(record["errors"])) for record in records if record["errors"]),
        key=lambda item: (-item[1], item[0]),
    )

    methods = java_methods(java_files)

    metric_sections = []
    method_refs = defaultdict(list)
    unresolved = []

    for metric_rule in ["NPathComplexity", "CyclomaticComplexity"]:
        items = []
        for record in records:
            for error in record["errors"]:
                if error["rule"] != metric_rule:
                    continue
                value = parse_metric_value(error["message"])
                if value is None:
                    continue
                items.append(
                    {
                        "path": record["path"],
                        "abs_path": record["abs_path"],
                        "error": error,
                        "value": value,
                    }
                )

        items.sort(key=lambda item: (-item["value"], item["path"].as_posix(), item["error"]["line"]))
        top_items = items[:5]
        for item in top_items:
            method_info = build_method_info(methods, item["abs_path"], item["error"]["line"])
            if method_info is None:
                unresolved.append((item["path"], item["error"], "metodo nao localizado"))
                continue
            item["method"] = method_info
            method_refs[
                (
                    method_info["file"],
                    method_info["line"],
                    method_info["end"],
                    method_info["name"],
                    method_info["signature"],
                    method_info["scope"],
                )
            ].append(
                {
                    "line": item["error"]["line"],
                    "rule": item["error"]["rule"],
                    "message": item["error"]["message"],
                }
            )

        metric_sections.append((metric_rule, top_items, len(items)))

    focus_rule_sections = {}
    for rule in FOCUS_METHOD_RULES:
        items = []
        for record in records:
            for error in record["errors"]:
                if error["rule"] != rule:
                    continue
                method_info = build_method_info(methods, record["abs_path"], error["line"])
                if method_info is None:
                    unresolved.append((record["path"], error, "metodo nao localizado"))
                    continue
                items.append({"path": record["path"], "error": error, "method": method_info})
                method_refs[
                    (
                        method_info["file"],
                        method_info["line"],
                        method_info["end"],
                        method_info["name"],
                        method_info["signature"],
                        method_info["scope"],
                    )
                ].append({"line": error["line"], "rule": error["rule"], "message": error["message"]})
        items.sort(key=lambda item: (item["path"].as_posix(), item["error"]["line"]))
        focus_rule_sections[rule] = items

    plain_rule_sections = {}
    for rule in FOCUS_PLAIN_RULES:
        items = []
        for record in records:
            for error in record["errors"]:
                if error["rule"] == rule:
                    items.append({"path": record["path"], "error": error})
        items.sort(key=lambda item: (item["path"].as_posix(), item["error"]["line"]))
        plain_rule_sections[rule] = items

    file_length_items = []
    for record in records:
        for error in record["errors"]:
            if error["rule"] == "FileLength":
                file_length_items.append({"path": record["path"], "error": error})
    file_length_items.sort(key=lambda item: (item["path"].as_posix(), item["error"]["line"]))

    if unresolved:
        print("ERRO: nao foi possivel associar todas as violacoes a um metodo.", file=sys.stderr)
        for path, error, reason in unresolved:
            print(
                f"  {path.as_posix()}:{error['line']} [{error['rule']}] {reason}: {error['message']}",
                file=sys.stderr,
            )
        raise SystemExit(2)

    write_snippets(method_refs)

    lines = []
    lines.append("SCRUM 5 - CHECKSTYLE - CLASSGRAPH")
    lines.append("=" * 72)
    lines.append(f"Versao do repositorio: classgraph-4.8.196")
    lines.append(f"Commit: 8f16afe2a8483bd8e5f020da31e9b870fb267f4c")
    lines.append(f"XML analisado: {XML_PATH.relative_to(REPO).as_posix()}")
    lines.append(f"Versao do Checkstyle no XML: {version}")
    lines.append("")
    lines.append("1. TOTAIS")
    lines.append("-" * 72)
    lines.append(f"Total de avisos (warning): {fmt_int(severity_counts.get('warning', 0))}")
    lines.append(f"Total de erros (error): {fmt_int(severity_counts.get('error', 0))}")
    lines.append(f"Total de informacoes (info): {fmt_int(severity_counts.get('info', 0))}")
    lines.append(f"Total geral de violacoes: {fmt_int(len(all_errors))}")
    lines.append("")
    lines.append("2. ARQUIVOS E FONTES")
    lines.append("-" * 72)
    lines.append(f"Entradas <file> no XML: {fmt_int(file_entries)}")
    lines.append(f"Arquivos com pelo menos um aviso: {fmt_int(files_with_warnings)}")
    lines.append(f"Arquivos .java em src/main/java: {fmt_int(len(java_files))}")
    lines.append(f"module-info.java no escopo src/main/java: {fmt_int(len(module_info_in_scope))}")
    lines.append(
        f"Fontes efetivamente analisadas: {fmt_int(len(java_files) - len(module_info_in_scope))}"
    )
    lines.append(f"module-info.java fora do escopo: {fmt_int(len(module_info_outside))}")
    for path in module_info_outside:
        lines.append(f"  - {path.relative_to(REPO).as_posix()}")
    lines.append("")
    lines.append("LOC DE SRC/MAIN")
    lines.append("-" * 72)
    lines.append(f"Linhas nao vazias em arquivos .java: {fmt_int(non_empty_lines)}")
    lines.append(f"Linhas fisicas em arquivos .java: {fmt_int(total_lines)}")
    lines.append(
        "Metodo: contagem de linhas com conteudo (linha.strip() nao vazia) em todos os "
        "arquivos .java de src/main/java. cloc nao esta instalado."
    )
    lines.append("")
    lines.append("3. AVISOS POR DIRETORIO DE PACOTE (NAO RECURSIVO)")
    lines.append("-" * 72)
    lines.append(
        f"{'Diretorio':<58} {'Arquivos':>8} {'Linhas nao vazias':>19} {'Avisos':>7} {'Avisos/1k':>10}"
    )
    total_pkg_files = 0
    total_pkg_non_empty = 0
    total_pkg_warnings = 0
    for directory in sorted(package_stats):
        data = package_stats[directory]
        total_pkg_files += data["files"]
        total_pkg_non_empty += data["non_empty"]
        total_pkg_warnings += data["warnings"]
        rate = (data["warnings"] / data["non_empty"] * 1000) if data["non_empty"] else 0.0
        lines.append(
            f"{directory:<58} {data['files']:>8} {fmt_int(data['non_empty']):>19} "
            f"{data['warnings']:>7} {rate:>10.2f}"
        )
    total_rate = (total_pkg_warnings / total_pkg_non_empty * 1000) if total_pkg_non_empty else 0.0
    lines.append(
        f"{'TOTAL':<58} {total_pkg_files:>8} {fmt_int(total_pkg_non_empty):>19} "
        f"{total_pkg_warnings:>7} {total_rate:>10.2f}"
    )
    lines.append("")
    lines.append("4. AVISOS POR REGRA")
    lines.append("-" * 72)
    for rule, count in sorted(rule_counts.items(), key=lambda item: (-item[1], item[0])):
        lines.append(f"{rule:<35} {count:>6}")
    zero_rules = [rule for rule in CONFIGURED_RULES if rule_counts[rule] == 0]
    lines.append("")
    lines.append("Regras configuradas com zero avisos:")
    lines.append(", ".join(zero_rules) if zero_rules else "(nenhuma)")
    lines.append("")
    lines.append("5. TOP 12 ARQUIVOS COM MAIS AVISOS")
    lines.append("-" * 72)
    for path, count in file_rank[:12]:
        lines.append(f"{count:>6}  {path}")
    lines.append("")
    lines.append("6. TOP 5 NPATHCOMPLEXITY E CYCLOMATICCOMPLEXITY")
    lines.append("-" * 72)
    for metric_rule, items, total in metric_sections:
        lines.append(f"{metric_rule}: {total} violacoes acima do limite configurado")
        if not items:
            lines.append("  (nenhuma)")
        for item in items:
            method = item["method"]
            lines.append(
                f"  {item['path'].as_posix()}:{item['error']['line']}  valor={fmt_int(item['value'])}"
            )
            lines.append(f"    metodo: {method['name']}")
            lines.append(f"    assinatura: {method['signature']}")
            lines.append(f"    mensagem: {item['error']['message']}")
        lines.append("")
    lines.append("7. METHODLENGTH, PARAMETERNUMBER E NESTEDIFDEPTH (TODOS OS AVISOS)")
    lines.append("-" * 72)
    for rule in FOCUS_METHOD_RULES:
        items = focus_rule_sections.get(rule, [])
        lines.append(f"{rule}: {len(items)} avisos")
        if not items:
            lines.append("  (nenhum)")
        for item in items:
            method = item["method"]
            lines.append(
                f"  {item['path'].as_posix()}:{item['error']['line']}  {item['error']['message']}"
            )
            lines.append(f"    metodo: {method['name']}")
            lines.append(f"    assinatura: {method['signature']}")
        lines.append("")
    lines.append("8. CLASSFANOUTCOMPLEXITY, CLASSDATAABSTRACTIONCOUPLING E CONSTANTNAME")
    lines.append("-" * 72)
    for rule in FOCUS_PLAIN_RULES:
        items = plain_rule_sections.get(rule, [])
        lines.append(f"{rule}: {len(items)} avisos")
        if not items:
            lines.append("  (nenhum)")
        for item in items:
            lines.append(
                f"  {item['path'].as_posix()}:{item['error']['line']}  {item['error']['message']}"
            )
        lines.append("")
    lines.append("9. FILELENGTH")
    lines.append("-" * 72)
    lines.append(f"FileLength: {len(file_length_items)} avisos")
    if not file_length_items:
        lines.append("  (nenhum)")
    for item in file_length_items:
        lines.append(
            f"  {item['path'].as_posix()}:{item['error']['line']}  {item['error']['message']}"
        )
    lines.append("")
    lines.append("10. TRECHOS DE METODOS")
    lines.append("-" * 72)
    lines.append(f"Arquivos gerados em {SNIPPETS_DIR.relative_to(REPO).as_posix()}/: {len(method_refs)}")
    lines.append(
        "Cada metodo referenciado por NPath, Cyclomatic, MethodLength, ParameterNumber ou "
        "NestedIfDepth foi salvo uma unica vez; metodos com mais de 40 linhas foram truncados "
        "nas primeiras 40 linhas a partir da declaracao."
    )

    OUT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Resumo gerado em {OUT_PATH}")
    print(f"Trechos gerados: {len(method_refs)}")


if __name__ == "__main__":
    main()
