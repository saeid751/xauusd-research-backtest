#!/usr/bin/env python3
"""Read-only Path B v2 source audit; emits a safe patch candidate, never edits source/data."""
from __future__ import annotations
import ast, hashlib, json, re, sys
from pathlib import Path
from datetime import datetime, timezone

EXCLUDE = {".git", ".venv", "venv", "node_modules", "__pycache__", ".pytest_cache"}
SOURCE_NAMES = {"path_b_restart_v2.py", "path_b_v2.py", "path_b_restart.py"}
OUTPUT_DIR = Path("experiments/path_b_v2_source_audit")
FUNCTION_FAMILIES = {
    "line_chart": {"line_chart", "plot_line_chart", "make_line_chart"},
    "shape": {"shape_matrix", "normalize_shape", "coarse_signature"},
    "discovery": {"discover_for_window", "discover_motifs", "find_motifs"},
    "input": {"locate_inputs", "find_inputs", "load_inputs"},
}
def sha256(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda:f.read(1024*1024), b""): h.update(b)
    return h.hexdigest()
def walk(root):
    for p in root.rglob("*.py"):
        if any(part in EXCLUDE for part in p.parts): continue
        if p.is_file(): yield p
def defs_and_calls(tree):
    defs=set(); calls=set()
    for n in ast.walk(tree):
        if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)): defs.add(n.name)
        elif isinstance(n,ast.Call) and isinstance(n.func,ast.Name): calls.add(n.func.id)
    return defs,calls
def line_chart_undefined_sampled(tree):
    found=[]
    for n in ast.walk(tree):
        if not isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) or n.name not in FUNCTION_FAMILIES["line_chart"]: continue
        args={a.arg for a in n.args.args+n.args.kwonlyargs}
        local=set(args)
        for x in ast.walk(n):
            if isinstance(x,(ast.Assign,ast.AnnAssign,ast.NamedExpr)):
                targets=x.targets if isinstance(x,ast.Assign) else [x.target]
                for t in targets:
                    for q in ast.walk(t):
                        if isinstance(q,ast.Name) and isinstance(q.ctx,(ast.Store,ast.Param)): local.add(q.id)
            elif isinstance(x,(ast.For,ast.comprehension)):
                t=x.target
                for q in ast.walk(t):
                    if isinstance(q,ast.Name): local.add(q.id)
        loads={x.id for x in ast.walk(n) if isinstance(x,ast.Name) and isinstance(x.ctx,ast.Load)}
        if "sampled" in loads and "sampled" not in local:
            found.append({"function":n.name,"line":n.lineno,"issue":"sampled is read but never defined locally"})
    return found
def patch_line_chart(source):
    tree=ast.parse(source)
    lines=source.splitlines(keepends=True)
    candidates=[]
    for n in ast.walk(tree):
        if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name in FUNCTION_FAMILIES["line_chart"]:
            seg="".join(lines[n.lineno-1:n.end_lineno])
            if re.search(r"\bsampled\s*\[",seg) and not re.search(r"\bsampled\s*=",seg):
                candidates.append(n)
    if len(candidates)!=1: return None
    n=candidates[0]
    seg="".join(lines[n.lineno-1:n.end_lineno])
    # Insert sampling from the actual dataframe argument; preserve source and never modify it.
    arg=n.args.args[0].arg if n.args.args else None
    if not arg: return None
    replacement=re.sub(
        r"(\s+import matplotlib\.pyplot as plt\s*\n)",
        r"\1        stride=max(1, len("+arg+r")//20000)\n        sampled="+arg+r".iloc[::stride]\n",
        seg, count=1
    )
    if replacement==seg or "sampled=" not in replacement: return None
    start=sum(len(x) for x in lines[:n.lineno-1])
    end=sum(len(x) for x in lines[:n.end_lineno])
    return source[:start]+replacement+source[end:]
def main():
    root=Path(sys.argv[1] if len(sys.argv)>1 else ".").resolve()
    candidates=[]
    for p in walk(root):
        if p.name.lower() in SOURCE_NAMES or ("path_b" in p.name.lower() and "v2" in p.name.lower()):
            try:
                raw=p.read_text(encoding="utf-8")
                tree=ast.parse(raw)
                defs,calls=defs_and_calls(tree)
                families={k:sorted(v & defs) for k,v in FUNCTION_FAMILIES.items()}
                findings=line_chart_undefined_sampled(tree)
                missing=sorted(calls-defs- set(dir(__builtins__)))
                candidates.append({
                    "path":str(p.relative_to(root)), "sha256":sha256(p),
                    "bytes":p.stat().st_size, "lines":len(raw.splitlines()),
                    "syntax":"PASS", "functions":families,
                    "undefined_sampled":findings,
                    "calls_without_local_definition_or_builtin":missing[:100],
                    "patch_candidate":None
                })
                if findings:
                    patched=patch_line_chart(raw)
                    if patched:
                        out=OUTPUT_DIR/"patch_candidates"/(p.stem+"_linechart_fixed.py")
                        out.parent.mkdir(parents=True,exist_ok=True)
                        out.write_text(patched,encoding="utf-8")
                        ast.parse(out.read_text(encoding="utf-8"))
                        candidates[-1]["patch_candidate"]=str(out)
                        candidates[-1]["patch_sha256"]=sha256(out)
            except Exception as e:
                candidates.append({"path":str(p.relative_to(root)),"sha256":sha256(p),"syntax":"FAIL","error":repr(e)})
    report={
        "created_utc":datetime.now(timezone.utc).isoformat(),
        "root":str(root),
        "mode":"READ_ONLY_SOURCE_AUDIT; original scripts and market data are never modified",
        "candidate_count":len(candidates),
        "candidates":candidates,
        "interpretation":{
            "source_selection":"Review the exact executed source using run logs/command evidence; filename similarity alone is not proof.",
            "different_implementations":"The script inventories function families and does not assume discover_for_window/line_chart/shape_matrix exist.",
            "patch_policy":"A corrected copy is emitted only for a single confirmed line-chart function reading undefined sampled; original remains untouched.",
            "limits":"Static audit only. It does not prove runtime correctness, data integrity, motif quality, or profitability."
        }
    }
    OUTPUT_DIR.mkdir(parents=True,exist_ok=True)
    dest=OUTPUT_DIR/"source_audit_report.json"
    dest.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps({"status":"COMPLETED","report":str(dest),"candidates":len(candidates),
      "undefined_sampled":[{"path":x["path"],"issues":x.get("undefined_sampled")} for x in candidates if x.get("undefined_sampled")],
      "patches":[x["patch_candidate"] for x in candidates if x.get("patch_candidate")]},ensure_ascii=False,indent=2))
if __name__=="__main__": main()
