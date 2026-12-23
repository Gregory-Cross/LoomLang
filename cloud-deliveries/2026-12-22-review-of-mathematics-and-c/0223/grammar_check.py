"""My own transcription of the line forms that the author's reader accepts, tried on real printed units.
It is written from reading reader.py; it neither runs nor imports it. It looks at line forms, caps and operations, not at the reader's relations between rows.
usage: python3 -B grammar_check.py <bundles> [name part]"""
import re, sys, collections
from pathlib import Path
D, N = r"(?:0|[1-9]\d{0,6})", r'"[A-Za-z_][\w-]*(?:\.[A-Za-z_][\w-]*)*"'
O = rf"(?:{N}|NULL)"; OPS = "ENTRY|LOCAL|LITERAL|CALL|LET|ADD|SUB|TUPLE|GET|LENGTH"
table = [rf"static const char \*const formals_\d+\[\]=\{{{N}(,{N})*\}};", rf"static const size_t (args_\d+|written)\[\]=\{{{D}(,{D})*\}};",
         r"static const node nodes\[\]=\{", r"\};",
         rf"\{{{N},{N},{O},({OPS}),{D},{D},{D},{D},{N},{O},{D},{D},{D},(args_\d+|NULL),(formals_\d+|NULL),{D}\}},"]
bad = "(M1_INVALID|false)"
body = [r"static __attribute__\(\(noinline\)\) m1_status root\(run \*r\) \{", rf"cell frame\[{D}\]=\{{0\}};( activation f=\{{\.cells=frame\}};)?",
        r"static __attribute__\(\(noinline,unused\)\) bool definition_\d+\(run \*r,activation \*caller,size_t call,cell \*pass\) \{",
        r"activation f=\{\.cells=frame,\.number=.*\+1\};", rf"if\(!a1_(open|step|return|move|bind|tail|jump)\(r,&f,{D}\)\) goto stop;", "goto body;", "body:", "stop:",
        r"a1_close\(r,&f\);", r"a1_abandon\(r,&f\);", rf"if\(!a1_receive\(r,&f,({D}),pass\+\1\)\) return false;", rf"if\(!a1_release\(r,&f,({D}|SIZE_MAX),false\)\) return {bad};",
        rf"\{{ cell pass\[{D}\]=\{{frame\[{D}\](,frame\[{D}\])*\}};", rf"frame\[{D}\]=\(cell\)\{{0\}};", r"A1_GUARD\(stack_call,fill\(\);\)",
        rf"if\(!definition_\d+\(r,&f,{D},pass\)\) goto stop; \}}", rf"if\(r->fault\) return {bad};", rf"for\(size_t i={D};i-->0;\) if\(!a1_release\(r,&f,i,true\)\) return {bad};",
        r"if\(!a1_project\(r\)\) \{ if\(r->transport_stop \|\| r->resource\) goto stop; return M1_INVALID; \}", r"return (M1_DONE|true|false);",
        r"if\(r->transport_stop \|\| r->resource\) \{ if\(!a1_release\(r,&f,SIZE_MAX,true\)\) return M1_INVALID; return M1_INCOMPLETE; \}",
        r"return a1_project\(r\)\?M1_DONE:M1_INCOMPLETE;", r"\}"]
accepted = re.compile("|".join(f"(?:{x.replace(chr(92) + '1', '(?:' + D + ')')})" for x in table + body))
whole, part, first = collections.Counter(), collections.Counter(), collections.Counter(); seen = set()
for p in sorted(Path(sys.argv[1]).glob("*/program.c")):
    if len(sys.argv) > 2 and sys.argv[2] not in p.parent.name: continue
    text = p.read_text()
    if text in seen: continue
    seen.add(text); lines = text.splitlines(); ed = "E3" if "LOOM_A3" in text else "E2" if "LOOM_A2" in text else "E1"
    whole[ed, "ACCEPTED" if all(accepted.fullmatch(x) for x in lines) else "refused at line %d" % next(i for i, x in enumerate(lines, 1) if not accepted.fullmatch(x))] += 1
    keep, on = [], False
    for x in lines:
        if re.match(r"static const (char \*const formals_|size_t (args_|written))", x): keep.append(x)
        elif x == "static const node nodes[]={" or re.match(r"static __attribute__\(\(noinline(,unused)?\)\) (m1_status root|bool definition_)", x): on = True
        if on: keep.append(x)
        if on and x == "};" or on and x == "}" and not keep[-2].startswith(("goto body", "if(!a1_release(r,&f", "if(!a1_step", "}")) : on = False
        if x.startswith("m1_status a1_root"): on = False; keep = keep[:-1] if keep[-1] == x else keep
    out = next((x for x in keep if not accepted.fullmatch(x)), None)
    capped = sum(x.startswith('{"') for x in keep) > 100 or len(keep) > 1200 or any(int(n) > 100 for n in re.findall(r"cell frame\[(\d+)", text))
    part[ed, "refused: line form" if out else "refused: cap" if capped else "every line form accepted"] += 1
    if out: first[ed, re.sub(r"\d+", "N", re.sub(r'"[^"]*"', "S", out))[:110]] += 1
for t, c in (("whole units", whole), ("the author's fragment cut out of them", part), ("first line refused", first)):
    print("==", t); [print("  ", n, *k) for k, n in c.most_common(14)]
