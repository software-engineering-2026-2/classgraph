#!/usr/bin/env python3
"""Gera CSVs tidy e o resumo de métricas a partir das saídas brutas de CK, cloc, SpotBugs e PMD.

Usa apenas a biblioteca padrão. Executar a partir de qualquer diretório:
    python3 quality-reports/gerar-resumos.py

Entradas ausentes geram arquivos só com cabeçalho e a marca "não disponível"; nenhum valor é inventado.
P90 usa o método do posto mais próximo: valores ordenados, índice ceil(0.90 * n) - 1.
"""

import csv
import math
import os
import statistics
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict

QR = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(QR)
NA = "não disponível"

CLASS_METRICS = [
    "loc", "wmc", "cbo", "cboModified", "fanin", "fanout", "dit", "noc", "rfc", "lcom", "lcom*",
    "tcc", "lcc", "nosi", "totalMethodsQty", "totalFieldsQty", "visibleMethodsQty", "maxNestedBlocksQty",
]
METHOD_METRICS = ["loc", "wmc", "parametersQty", "maxNestedBlocksQty"]
DERIVED = [
    "methodsQty", "methodsLocTotal", "methodsLocMean", "methodsLocMax",
    "methodsWmcTotal", "methodsWmcMean", "methodsWmcMax", "methodsMaxParameters",
]
SB_SEVERITY = {"1": "High", "2": "Medium", "3": "Low"}
PMD_SEVERITY = {"1": "High", "2": "Medium", "3": "Medium", "4": "Low", "5": "Info"}
SMELLS_HEADER = ["id", "smell", "class", "file", "line", "severity", "occurrences", "loc", "wmc", "cbo",
                 "lcom_star", "evidence_tool", "evidence_rule", "impact", "refactoring"]


def path(*parts):
    return os.path.join(QR, *parts)


def read_csv(p):
    if not os.path.exists(p):
        return None
    with open(p, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def write_csv(p, header, rows):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        for r in rows:
            w.writerow([fmt(r.get(h, "")) for h in header])


def fmt(v):
    if isinstance(v, float):
        return f"{v:.4f}".rstrip("0").rstrip(".") if not math.isnan(v) else ""
    return "" if v is None else v


def num(v):
    try:
        x = float(v)
        return None if math.isnan(x) else x
    except (TypeError, ValueError):
        return None


def rel(p):
    p = p.replace("\\", "/")
    i = p.find("src/main/java/")
    return p[i:] if i >= 0 else os.path.relpath(p, REPO)


def p90(sorted_vals):
    return sorted_vals[math.ceil(0.90 * len(sorted_vals)) - 1]


def stats(vals):
    vals = sorted(v for v in vals if v is not None)
    if not vals:
        return None
    return {"count": len(vals), "mean": statistics.fmean(vals), "median": statistics.median(vals),
            "min": vals[0], "max": vals[-1], "p90": p90(vals)}


# ---------------------------------------------------------------------------- métricas

def load_metrics():
    classes = read_csv(path("metrics", "raw", "class.csv"))
    methods = read_csv(path("metrics", "raw", "method.csv"))
    cloc = read_csv(path("metrics", "raw", "cloc-by-file.csv"))
    classes = sorted(classes or [], key=lambda r: r["class"])
    methods = sorted(methods or [], key=lambda r: (r["class"], int(r.get("line") or 0), r["method"]))
    cloc_rows = [r for r in (cloc or []) if r.get("language") != "SUM" and r.get("filename")]
    cloc_sum = next((r for r in (cloc or []) if r.get("language") == "SUM"), None)
    return classes, methods, cloc_rows, cloc_sum, cloc is not None


def per_class(classes, methods):
    by_class = defaultdict(list)
    for m in methods:
        by_class[m["class"]].append(m)
    out = []
    for c in classes:
        ms = by_class.get(c["class"], [])
        locs = [num(m["loc"]) or 0 for m in ms]
        wmcs = [num(m["wmc"]) or 0 for m in ms]
        params = [num(m["parametersQty"]) or 0 for m in ms]
        row = {"class": c["class"], "file": rel(c["file"]), "type": c["type"]}
        row.update({k: c.get(k, "") for k in CLASS_METRICS})
        row.update({
            "methodsQty": len(ms),
            "methodsLocTotal": sum(locs) if ms else "",
            "methodsLocMean": statistics.fmean(locs) if ms else "",
            "methodsLocMax": max(locs) if ms else "",
            "methodsWmcTotal": sum(wmcs) if ms else "",
            "methodsWmcMean": statistics.fmean(wmcs) if ms else "",
            "methodsWmcMax": max(wmcs) if ms else "",
            "methodsMaxParameters": max(params) if ms else "",
        })
        out.append(row)
    return out


def method_label(m):
    return m["method"].split("/")[0]


def complex_methods(methods):
    out = []
    for m in methods:
        loc, wmc, par, nest = (num(m[k]) or 0 for k in METHOD_METRICS)
        reasons = [r for r, ok in (("loc>30", loc > 30), ("wmc>10", wmc > 10),
                                    ("parametersQty>4", par > 4), ("maxNestedBlocksQty>3", nest > 3)) if ok]
        if reasons:
            out.append({"class": m["class"], "method": m["method"], "file": rel(m["file"]), "line": m["line"],
                        "loc": int(loc), "wmc": int(wmc), "parametersQty": int(par),
                        "maxNestedBlocksQty": int(nest), "criteria": ";".join(reasons)})
    out.sort(key=lambda r: (-r["wmc"], -r["loc"], r["class"], r["method"]))
    return out


# ---------------------------------------------------------------------------- SpotBugs / PMD

def load_spotbugs():
    p = path("spotbugs", "raw", "spotbugsXml.xml")
    if not os.path.exists(p):
        return None
    root = ET.parse(p).getroot()
    cats = {c.get("category"): (c.findtext("Description") or c.get("category"))
            for c in root.findall("BugCategory")}
    patterns = {b.get("type"): (b.findtext("ShortDescription") or "") for b in root.findall("BugPattern")}
    rows = []
    for b in root.findall("BugInstance"):
        cls = b.find("Class")
        meth = b.find("Method")
        sl = b.find("SourceLine")  # SourceLine direto da instância = local principal
        if sl is None and meth is not None:
            sl = meth.find("SourceLine")
        if sl is None and cls is not None:
            sl = cls.find("SourceLine")
        line = (sl.get("start") if sl is not None else "") or ""
        rows.append({
            "tool": "SpotBugs",
            "category": b.get("category"),
            "category_description": cats.get(b.get("category"), ""),
            "rule": b.get("type"),
            "rule_description": patterns.get(b.get("type"), ""),
            "priority": b.get("priority"),
            "severity": SB_SEVERITY.get(b.get("priority"), b.get("priority")),
            "rank": b.get("rank"),
            "class": cls.get("classname") if cls is not None else "",
            "method": meth.get("name") if meth is not None else "",
            "file": ("src/main/java/" + sl.get("sourcepath")) if sl is not None and sl.get("sourcepath") else "",
            "line": line,
            "message": (b.findtext("LongMessage") or b.findtext("ShortMessage") or "").strip(),
        })
    rows.sort(key=lambda r: (r["priority"], r["category"], r["rule"], r["class"], int(r["line"] or 0)))
    return rows


def load_pmd():
    p = path("pmd", "raw", "pmd.xml")
    if not os.path.exists(p):
        return None
    ns = {"p": "http://pmd.sourceforge.net/report/2.0.0"}
    root = ET.parse(p).getroot()
    rows = []
    for f in root.findall("p:file", ns):
        for v in f.findall("p:violation", ns):
            pkg, cls = v.get("package") or "", v.get("class") or ""
            rows.append({
                "tool": "PMD",
                "category": v.get("ruleset"),
                "rule": v.get("rule"),
                "priority": v.get("priority"),
                "severity": PMD_SEVERITY.get(v.get("priority"), v.get("priority")),
                "class": f"{pkg}.{cls}" if pkg and cls else cls,
                "method": v.get("method") or "",
                "file": rel(f.get("name")),
                "line": v.get("beginline"),
                "end_line": v.get("endline"),
                "message": (v.text or "").strip(),
            })
    rows.sort(key=lambda r: (r["priority"], r["category"], r["rule"], r["file"], int(r["line"] or 0)))
    return rows


# ---------------------------------------------------------------------------- resumo Markdown

def md_table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "|".join("---" for _ in header) + "|"]
    out += ["| " + " | ".join(str(fmt(c)) for c in r) + " |" for r in rows]
    return "\n".join(out)


METRIC_DEFS = {
    "loc": "Linhas de código (sem brancos e comentários), contadas pelo CK",
    "wmc": "Weighted Methods per Class: soma da complexidade ciclomática dos métodos",
    "cbo": "Coupling Between Objects: tipos distintos dos quais a classe depende",
    "cboModified": "CBO contando dependências de entrada e de saída",
    "fanin": "Quantidade de classes que referenciam a classe",
    "fanout": "Quantidade de classes referenciadas pela classe",
    "dit": "Depth of Inheritance Tree",
    "noc": "Number of Children (subclasses diretas)",
    "rfc": "Response For a Class: métodos distintos invocados",
    "lcom": "Lack of Cohesion of Methods (versão original)",
    "lcom*": "LCOM normalizado (Henderson-Sellers), 0 = coesa, 1 = sem coesão",
    "tcc": "Tight Class Cohesion",
    "lcc": "Loose Class Cohesion",
    "nosi": "Number of Static Invocations",
    "totalMethodsQty": "Total de métodos declarados",
    "totalFieldsQty": "Total de atributos declarados",
    "visibleMethodsQty": "Métodos não privados",
    "maxNestedBlocksQty": "Profundidade máxima de blocos aninhados",
}


def write_summary(classes, methods, pc, cloc_rows, cloc_sum, cloc_ok, metric_rows, top_rows, cm):
    L = ["# Resumo de métricas — ClassGraph 4.8.196", "",
         "**Ferramentas utilizadas:** CK 0.7.0 (`metrics/raw/class.csv`, `metrics/raw/method.csv`) e cloc 2.11 "
         "(`metrics/raw/cloc-by-file.csv`). Estatísticas calculadas por `gerar-resumos.py` (Python 3.12.3).", "",
         f"- Classes analisadas pelo CK (inclui classes aninhadas, enums, interfaces e anônimas): **{len(classes)}**",
         f"- Métodos analisados pelo CK: **{len(methods)}**",
         f"- Arquivos analisados pelo cloc: **{len(cloc_rows) if cloc_ok else NA}**", ""]
    L += ["## Definições", "", md_table(["Métrica", "Nível", "Definição"],
          [[k, "classe", METRIC_DEFS[k]] for k in CLASS_METRICS] +
          [["method." + k, "método", d] for k, d in (
              ("loc", "Linhas de código do método"), ("wmc", "Complexidade ciclomática do método"),
              ("parametersQty", "Quantidade de parâmetros"),
              ("maxNestedBlocksQty", "Profundidade máxima de aninhamento"))] +
          [["derivada." + k, "classe", "Agregado de method.csv por classe"] for k in DERIVED] +
          [["cloc." + k, "arquivo/projeto", d] for k, d in (
              ("code", "Linhas de código"), ("comment", "Linhas de comentário"), ("blank", "Linhas em branco"),
              ("total", "code + comment + blank"), ("commentDensity", "comment / (code + comment)"))]), ""]
    L += ["## Estatísticas descritivas", "",
          "P90 pelo posto mais próximo (`ceil(0,90·n) − 1` sobre os valores ordenados). "
          "O CK grava NaN em tcc e lcc para classes sem pares de métodos comparáveis (97 de 270 aqui); "
          "essas linhas são excluídas da estatística, por isso `count` varia. Nesta execução, o CK 0.7.0 "
          "produziu apenas 0 ou -1 para tcc/lcc nas demais classes, valores degenerados que não devem ser "
          "interpretados como coesão; use lcom* como medida de coesão.", "",
          md_table(["Fonte", "Métrica", "count", "média", "mediana", "mín", "máx", "P90"],
                   [[r["source"], r["metric"], r["count"], r["mean"], r["median"], r["min"], r["max"], r["p90"]]
                    for r in metric_rows]), ""]
    if cloc_ok and cloc_sum:
        code, com, blank = (int(cloc_sum[k]) for k in ("code", "comment", "blank"))
        L += ["## Totais do projeto (cloc)", "", md_table(
            ["code", "comment", "blank", "total", "densidade de comentários"],
            [[code, com, blank, code + com + blank, f"{com / (code + com):.1%}"]]), "",
            "O CK conta LOC por classe (classes aninhadas são contadas também na externa), "
            "enquanto o cloc conta por arquivo; os números não devem ser somados ou comparados diretamente.", ""]
    L += ["## Top 10 classes por LOC, WMC e CBO (CK)", ""]
    for k in ("loc", "wmc", "cbo"):
        top = sorted(pc, key=lambda r: -(num(r[k]) or 0))[:10]
        L += [f"### Ordenado por {k.upper()}", "", md_table(["Classe", "loc", "wmc", "cbo", "lcom*"],
              [[r["class"], r["loc"], r["wmc"], r["cbo"], r["lcom*"]] for r in top]), ""]
    L += ["## Top 15 métodos por complexidade (CK)", "",
          f"{len(cm)} métodos atendem a pelo menos uma heurística (LOC > 30, WMC > 10, parâmetros > 4, "
          "aninhamento > 3); lista completa em `chart-data/metodos-complexos.csv`.", "",
          md_table(["Classe", "Método", "Linha", "LOC", "WMC", "Parâm.", "Aninh."],
                   [[r["class"].split(".")[-1], method_label(r), r["line"], r["loc"], r["wmc"],
                     r["parametersQty"], r["maxNestedBlocksQty"]] for r in cm[:15]]), ""]
    L += ["## Interpretação", "",
          "As distribuições são fortemente assimétricas: a mediana das métricas de tamanho e complexidade é "
          "baixa, mas o máximo fica dezenas de vezes acima do P90. Isso indica que a maior parte das classes é "
          "pequena e que a complexidade está concentrada em poucas classes centrais do scanner "
          "(`ClassInfo`, `Classfile`, `ClassGraph`, `Scanner`, `ScanResult`, `ClasspathFinder` e afins). "
          "Essas classes são os candidatos naturais a Large Class / God Class e foram verificadas "
          "manualmente em `bad-smells/relatorio-bad-smells.md`.", "",
          "## Limitações", "",
          "- O CK analisa código-fonte sem resolver todos os tipos; CBO/RFC podem subestimar dependências.",
          "- Classes anônimas e aninhadas aparecem como linhas próprias no CK.",
          "- tcc e lcc do CK 0.7.0 vieram degenerados (somente 0, -1 ou NaN); mantidos por rastreabilidade, "
          "mas excluídos da interpretação.",
          "- Não há matplotlib/pandas no ambiente: nenhuma figura foi gerada; os CSVs em `chart-data/` "
          "estão prontos para gráficos externos.", ""]
    with open(path("metrics", "resumo-metricas.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L))


# ---------------------------------------------------------------------------- main

def main():
    classes, methods, cloc_rows, cloc_sum, cloc_ok = load_metrics()
    pc = per_class(classes, methods)
    write_csv(path("metrics", "metricas-por-classe.csv"), ["class", "file", "type"] + CLASS_METRICS + DERIVED, pc)

    metric_rows = []
    for k in CLASS_METRICS:
        s = stats(num(c.get(k)) for c in classes)
        metric_rows.append({"source": "CK class.csv", "level": "class", "metric": k, **(s or {})})
    for k in METHOD_METRICS:
        s = stats(num(m.get(k)) for m in methods)
        metric_rows.append({"source": "CK method.csv", "level": "method", "metric": k, **(s or {})})
    for k in DERIVED:
        s = stats(num(r.get(k)) for r in pc)
        metric_rows.append({"source": "derivada", "level": "class", "metric": k, **(s or {})})
    if cloc_ok:
        for k in ("code", "comment", "blank"):
            s = stats(num(r.get(k)) for r in cloc_rows)
            metric_rows.append({"source": "cloc", "level": "file", "metric": k, **(s or {})})
        s = stats(int(r["code"]) + int(r["comment"]) + int(r["blank"]) for r in cloc_rows)
        metric_rows.append({"source": "cloc", "level": "file", "metric": "total", **(s or {})})
        s = stats(int(r["comment"]) / (int(r["code"]) + int(r["comment"]))
                  for r in cloc_rows if int(r["code"]) + int(r["comment"]))
        metric_rows.append({"source": "cloc", "level": "file", "metric": "commentDensity", **(s or {})})
    else:
        metric_rows.append({"source": "cloc", "level": "file", "metric": NA})
    write_csv(path("chart-data", "metricas-resumo.csv"),
              ["source", "level", "metric", "count", "mean", "median", "min", "max", "p90"], metric_rows)

    top = {}
    for k in ("loc", "wmc", "cbo"):
        for rank, r in enumerate(sorted(pc, key=lambda r: (-(num(r[k]) or 0), r["class"]))[:10], 1):
            top.setdefault(r["class"], {**r, "top_by": []})["top_by"].append(f"{k}#{rank}")
    top_rows = sorted(top.values(), key=lambda r: -(num(r["loc"]) or 0))
    for r in top_rows:
        r["top_by"] = ";".join(r["top_by"])
    write_csv(path("chart-data", "top-classes-loc-wmc-cbo.csv"),
              ["class", "file", "loc", "wmc", "cbo", "fanout", "lcom*", "totalMethodsQty", "totalFieldsQty", "top_by"],
              top_rows)

    cm = complex_methods(methods)
    write_csv(path("chart-data", "metodos-complexos.csv"),
              ["class", "method", "file", "line", "loc", "wmc", "parametersQty", "maxNestedBlocksQty", "criteria"], cm)

    write_summary(classes, methods, pc, cloc_rows, cloc_sum, cloc_ok, metric_rows, top_rows, cm)

    sb = load_spotbugs()
    sb_header = ["tool", "category", "category_description", "rule", "rule_description", "priority", "severity",
                 "rank", "class", "method", "file", "line", "message"]
    write_csv(path("spotbugs", "achados.csv"), sb_header, sb or [])
    pmd = load_pmd()
    pmd_header = ["tool", "category", "rule", "priority", "severity", "class", "method", "file", "line",
                  "end_line", "message"]
    write_csv(path("pmd", "achados.csv"), pmd_header, pmd or [])

    agg = Counter((r["tool"], r["category"], r["severity"]) for r in (sb or []) + (pmd or []))
    rows = [{"tool": t, "category": c, "severity": s, "count": n} for (t, c, s), n in sorted(agg.items())]
    if sb is None:
        rows.append({"tool": "SpotBugs", "category": NA})
    if pmd is None:
        rows.append({"tool": "PMD", "category": NA})
    write_csv(path("chart-data", "achados-por-ferramenta-categoria-severidade.csv"),
              ["tool", "category", "severity", "count"], rows)

    smells = read_csv(path("bad-smells", "bad-smells.csv"))
    if smells is not None:
        c = Counter((r["smell"], r["severity"]) for r in smells)
        occ = defaultdict(int)
        for r in smells:
            occ[(r["smell"], r["severity"])] += int(r["occurrences"] or 0)
        write_csv(path("chart-data", "smells-por-tipo-severidade.csv"),
                  ["smell", "severity", "instances", "occurrences"],
                  [{"smell": s, "severity": v, "instances": n, "occurrences": occ[(s, v)]}
                   for (s, v), n in sorted(c.items())])

    n_metrics = sum(1 for r in metric_rows if r.get("count"))
    print(f"métricas com valores: {n_metrics}")
    print(f"classes (CK): {len(classes)}")
    print(f"métodos (CK): {len(methods)}")
    print(f"arquivos (cloc): {len(cloc_rows) if cloc_ok else NA}")
    print(f"métodos complexos: {len(cm)}")
    print(f"achados SpotBugs: {len(sb) if sb is not None else NA}")
    print(f"achados PMD: {len(pmd) if pmd is not None else NA}")
    print(f"smells confirmados: {len(smells) if smells is not None else NA}"
          + (f" ({len({r['smell'] for r in smells})} tipos)" if smells else ""))


if __name__ == "__main__":
    main()
