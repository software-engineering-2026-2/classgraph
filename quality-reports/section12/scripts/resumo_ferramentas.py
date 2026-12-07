#!/usr/bin/env python3
"""Gera achados.csv e resumo.txt das ferramentas da Seção 12.

Uso:
    python3 resumo_ferramentas.py pmd --xml ... --repo ... --out ...
    python3 resumo_ferramentas.py spotbugs --xml ... --repo ... --out ...
    python3 resumo_ferramentas.py ck --class-csv ... --method-csv ... --out ...
    python3 resumo_ferramentas.py comportamento --test-log ... --out ...
    python3 resumo_ferramentas.py all --repo ... --out ...

Somente biblioteca padrão do Python 3.
"""
import argparse
import csv
import re
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

DEFAULT_TARGET_FILE = "src/main/java/nonapi/io/github/classgraph/classpath/ClasspathOrder.java"
DEFAULT_TARGET_CLASS = "nonapi.io.github.classgraph.classpath.ClasspathOrder"
DEFAULT_METHOD_PREFIX = "addClasspathEntry/4[java.lang.Object,java.lang.ClassLoader"
DEFAULT_METHOD_START = 377
DEFAULT_METHOD_END = 606

CATEGORY_DESCRIPTIONS = {
    "I18N": "Internationalization",
    "MALICIOUS_CODE": "Malicious code vulnerability",
    "STYLE": "Style",
    "PERFORMANCE": "Performance",
    "CORRECTNESS": "Correctness",
    "BAD_PRACTICE": "Bad practice",
    "SECURITY": "Security",
    "MT_CORRECTNESS": "Multithreaded correctness",
    "EXPERIMENTAL": "Experimental",
    "NOISE": "Noise",
}


def local_name(tag):
    return tag.rsplit("}", 1)[-1]


def rel_path(path, repo):
    try:
        return str(Path(path).resolve().relative_to(Path(repo).resolve()))
    except (ValueError, OSError):
        return str(path)


def ensure_dir(path):
    path = Path(path)
    path.mkdir(parents=True, exist_ok=True)
    return path


def write_csv(path, fieldnames, rows):
    with Path(path).open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def pmd_rows(xml_path, repo):
    root = ET.parse(xml_path).getroot()
    rows = []
    for file_el in root.iter():
        if local_name(file_el.tag) != "file":
            continue
        file_rel = rel_path(file_el.get("name", ""), repo)
        for violation in file_el:
            if local_name(violation.tag) != "violation":
                continue
            priority = int(violation.get("priority", "5"))
            severity = "High" if priority == 1 else ("Medium" if priority in (2, 3) else "Low")
            rows.append({
                "tool": "PMD",
                "category": violation.get("ruleset", ""),
                "rule": violation.get("rule", ""),
                "priority": priority,
                "severity": severity,
                "class": violation.get("class", ""),
                "method": violation.get("method", ""),
                "file": file_rel,
                "line": int(violation.get("beginline", "0")),
                "end_line": int(violation.get("endline", "0")),
                "message": " ".join("".join(violation.itertext()).split()),
            })
    return root, rows


def run_pmd(args):
    out = ensure_dir(args.out)
    root, rows = pmd_rows(args.xml, args.repo)
    rows.sort(key=lambda r: (r["file"], r["line"], r["rule"]))
    write_csv(
        out / "achados.csv",
        ["tool", "category", "rule", "priority", "severity", "class", "method",
         "file", "line", "end_line", "message"],
        rows,
    )
    by_rule = Counter(r["rule"] for r in rows)
    target = [r for r in rows if r["file"] == args.target_file]
    lines = [
        "SECAO 12 - PMD - " + args.label,
        "=" * 72,
        f"PMD version: {root.get('version', '')}",
        f"Total de achados: {len(rows)}",
        "",
        "Achados por regra:",
    ]
    for rule, count in by_rule.most_common():
        lines.append(f"  {rule:40} {count}")
    lines.extend(["", f"Alvo: {args.target_file}", "-" * 72])
    if not target:
        lines.append("  (nenhum achado)")
    for r in sorted(target, key=lambda x: (x["line"], x["rule"])):
        lines.append(f"  linha {r['line']:>4}-{r['end_line']:<4} {r['rule']:28} {r['message']}")
    lines.extend(["", "CSV: achados.csv"])
    (out / "resumo.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"PMD: {len(rows)} achados; {len(target)} no arquivo alvo")


def spotbugs_rows(xml_path, repo):
    root = ET.parse(xml_path).getroot()
    patterns = {}
    for pattern in root.findall("BugPattern"):
        patterns[pattern.get("type")] = {
            "category": pattern.get("category", ""),
            "short": pattern.get("shortDescription", ""),
        }
    rows = []
    for bug in root.findall("BugInstance"):
        bug_type = bug.get("type", "")
        priority = int(bug.get("priority", "3"))
        severity = "High" if priority == 1 else ("Medium" if priority == 2 else "Low")
        source_line = bug.find("SourceLine")
        class_el = bug.find("Class")
        method_el = bug.find("Method")
        classname = class_el.get("classname", "") if class_el is not None else ""
        method = method_el.get("name", "") if method_el is not None else ""
        sourcefile = source_line.get("sourcefile", "") if source_line is not None else ""
        sourcepath = source_line.get("sourcepath", "") if source_line is not None else ""
        if sourcepath:
            file_rel = rel_path(sourcepath, repo)
        elif sourcefile and classname:
            package = classname.rsplit(".", 1)[0] if "." in classname else ""
            file_rel = (package.replace(".", "/") + "/" if package else "") + sourcefile
        else:
            file_rel = sourcefile
        line = int(source_line.get("start", "0")) if source_line is not None else 0
        long_message = bug.find("LongMessage")
        message = " ".join("".join(long_message.itertext()).split()) if long_message is not None else ""
        pattern = patterns.get(bug_type, {})
        rows.append({
            "tool": "SpotBugs",
            "category": pattern.get("category", bug.get("category", "")),
            "category_description": CATEGORY_DESCRIPTIONS.get(pattern.get("category", ""), ""),
            "rule": bug_type,
            "rule_description": pattern.get("short", ""),
            "priority": priority,
            "severity": severity,
            "rank": bug.get("rank", ""),
            "class": classname,
            "method": method,
            "file": file_rel,
            "line": line,
            "message": message,
        })
    return root, rows


def run_spotbugs(args):
    out = ensure_dir(args.out)
    root, rows = spotbugs_rows(args.xml, args.repo)
    rows.sort(key=lambda r: (r["file"], r["line"], r["rule"]))
    write_csv(
        out / "achados.csv",
        ["tool", "category", "category_description", "rule", "rule_description",
         "priority", "severity", "rank", "class", "method", "file", "line", "message"],
        rows,
    )
    by_type = Counter(r["rule"] for r in rows)
    target = [
        r for r in rows
        if r["class"] == args.target_class
        or r["file"] == args.target_file
        or r["file"].endswith("ClasspathOrder.java")
    ]
    lines = [
        "SECAO 12 - SPOTBUGS - " + args.label,
        "=" * 72,
        f"SpotBugs version: {root.get('version', '')}",
        f"Total de achados: {len(rows)}",
        "",
        "Achados por tipo (top 15):",
    ]
    for bug_type, count in by_type.most_common(15):
        lines.append(f"  {bug_type:48} {count}")
    lines.extend(["", f"Alvo: {args.target_class}", "-" * 72])
    if not target:
        lines.append("  (nenhum achado)")
    for r in sorted(target, key=lambda x: (x["line"], x["rule"])):
        lines.append(f"  linha {r['line']:>4} {r['rule']:42} {r['message'][:160]}")
    lines.extend(["", "CSV: achados.csv"])
    (out / "resumo.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"SpotBugs: {len(rows)} achados; {len(target)} no alvo")


def run_ck(args):
    out = ensure_dir(args.out)
    with Path(args.class_csv).open(newline="", encoding="utf-8") as fh:
        classes = list(csv.DictReader(fh))
    with Path(args.method_csv).open(newline="", encoding="utf-8") as fh:
        methods = list(csv.DictReader(fh))
    class_row = next(
        (r for r in classes if r["class"] == args.target_class and r["type"] == "class"),
        None,
    )
    method_row = next(
        (r for r in methods
         if r["class"] == args.target_class and r["method"].startswith(args.target_method_prefix)),
        None,
    )
    lines = [
        "SECAO 12 - CK - " + args.label,
        "=" * 72,
        "CK 0.7.0; escopo: src/main/java",
        "",
        f"CLASSE ALVO: {args.target_class}",
    ]
    class_keys = ["wmc", "dit", "noc", "rfc", "lcom", "lcom*", "totalMethodsQty",
                  "totalFieldsQty", "loc", "maxNestedBlocksQty", "anonymousClassesQty",
                  "innerClassesQty"]
    if class_row:
        for key in class_keys:
            lines.append(f"  {key:24} {class_row.get(key, '')}")
    else:
        lines.append("  (classe não encontrada)")
    lines.extend(["", "METODO ALVO: " + args.target_method_prefix])
    method_keys = ["line", "wmc", "loc", "parametersQty", "comparisonsQty", "loopQty",
                   "tryCatchQty", "maxNestedBlocksQty", "variablesQty",
                   "methodsInvokedQty", "logStatementsQty"]
    if method_row:
        for key in method_keys:
            lines.append(f"  {key:24} {method_row.get(key, '')}")
    else:
        lines.append("  (método não encontrado)")
    lines.extend(["", "TOP 10 CLASSES POR WMC"])
    for row in sorted(classes, key=lambda r: int(r.get("wmc", 0) or 0), reverse=True)[:10]:
        lines.append(f"  WMC={int(row.get('wmc', 0) or 0):>4}  LOC={int(row.get('loc', 0) or 0):>4}  {row['class']}")
    lines.extend(["", "TOP 10 CLASSES POR LOC"])
    for row in sorted(classes, key=lambda r: int(r.get("loc", 0) or 0), reverse=True)[:10]:
        lines.append(f"  LOC={int(row.get('loc', 0) or 0):>4}  WMC={int(row.get('wmc', 0) or 0):>4}  {row['class']}")
    lines.extend(["", "Arquivos brutos: class.csv, method.csv, ck.log"])
    (out / "resumo.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("CK: resumo gerado")


def run_comportamento(args):
    out = ensure_dir(args.out)
    text = Path(args.test_log).read_text(encoding="utf-8", errors="replace")
    matches = re.findall(
        r"Tests run:\s*(\d+),\s*Failures:\s*(\d+),\s*Errors:\s*(\d+),\s*Skipped:\s*(\d+)",
        text,
    )
    build = "BUILD FAILURE" if "BUILD FAILURE" in text else (
        "BUILD SUCCESS" if "BUILD SUCCESS" in text else "BUILD DESCONHECIDO"
    )
    lines = [
        "SECAO 12 - COMPORTAMENTO - " + args.label,
        "=" * 72,
    ]
    if matches:
        total, failures, errors, skipped = matches[-1]
        lines.append(f"Tests run: {total}, Failures: {failures}, Errors: {errors}, Skipped: {skipped}")
    else:
        lines.append("Tests run: (não encontrado no log)")
    lines.append(build)
    (out / "resumo.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("Comportamento: resumo gerado")


def run_all(args):
    out = ensure_dir(args.out)
    pmd_xml = out / "pmd" / "pmd.xml"
    if pmd_xml.exists():
        run_pmd(argparse.Namespace(
            xml=str(pmd_xml), repo=args.repo, out=str(out / "pmd"),
            target_file=args.target_file, label=args.label,
        ))
    else:
        print("PMD: XML não encontrado; resumo não gerado")
    spotbugs_xml = out / "spotbugs" / "spotbugsXml.xml"
    if spotbugs_xml.exists():
        run_spotbugs(argparse.Namespace(
            xml=str(spotbugs_xml), repo=args.repo, out=str(out / "spotbugs"),
            target_class=args.target_class, target_file=args.target_file, label=args.label,
        ))
    else:
        print("SpotBugs: XML não encontrado; resumo não gerado")
    class_csv = out / "ck" / "class.csv"
    method_csv = out / "ck" / "method.csv"
    if class_csv.exists() and method_csv.exists():
        run_ck(argparse.Namespace(
            class_csv=str(class_csv), method_csv=str(method_csv), out=str(out / "ck"),
            target_class=args.target_class, target_method_prefix=args.target_method_prefix,
            label=args.label,
        ))
    else:
        print("CK: CSVs não encontrados; resumo não gerado")
    test_log = out / "comportamento" / "test.log"
    if test_log.exists():
        run_comportamento(argparse.Namespace(
            test_log=str(test_log), out=str(out / "comportamento"), label=args.label,
        ))
    else:
        print("Comportamento: log não encontrado; resumo não gerado")


def build_parser():
    parser = argparse.ArgumentParser(description="Resumos das ferramentas da Seção 12")
    sub = parser.add_subparsers(dest="command", required=True)

    pmd = sub.add_parser("pmd")
    pmd.add_argument("--xml", required=True)
    pmd.add_argument("--repo", required=True)
    pmd.add_argument("--out", required=True)
    pmd.add_argument("--target-file", default=DEFAULT_TARGET_FILE)
    pmd.add_argument("--label", default="AUTOMATICO")
    pmd.set_defaults(func=run_pmd)

    spotbugs = sub.add_parser("spotbugs")
    spotbugs.add_argument("--xml", required=True)
    spotbugs.add_argument("--repo", required=True)
    spotbugs.add_argument("--out", required=True)
    spotbugs.add_argument("--target-class", default=DEFAULT_TARGET_CLASS)
    spotbugs.add_argument("--target-file", default=DEFAULT_TARGET_FILE)
    spotbugs.add_argument("--label", default="AUTOMATICO")
    spotbugs.set_defaults(func=run_spotbugs)

    ck = sub.add_parser("ck")
    ck.add_argument("--class-csv", required=True)
    ck.add_argument("--method-csv", required=True)
    ck.add_argument("--out", required=True)
    ck.add_argument("--target-class", default=DEFAULT_TARGET_CLASS)
    ck.add_argument("--target-method-prefix", default=DEFAULT_METHOD_PREFIX)
    ck.add_argument("--label", default="AUTOMATICO")
    ck.set_defaults(func=run_ck)

    comportamento = sub.add_parser("comportamento")
    comportamento.add_argument("--test-log", required=True)
    comportamento.add_argument("--out", required=True)
    comportamento.add_argument("--label", default="AUTOMATICO")
    comportamento.set_defaults(func=run_comportamento)

    all_cmd = sub.add_parser("all")
    all_cmd.add_argument("--repo", required=True)
    all_cmd.add_argument("--out", required=True)
    all_cmd.add_argument("--target-file", default=DEFAULT_TARGET_FILE)
    all_cmd.add_argument("--target-class", default=DEFAULT_TARGET_CLASS)
    all_cmd.add_argument("--target-method-prefix", default=DEFAULT_METHOD_PREFIX)
    all_cmd.add_argument("--label", default="AUTOMATICO")
    all_cmd.set_defaults(func=run_all)
    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
