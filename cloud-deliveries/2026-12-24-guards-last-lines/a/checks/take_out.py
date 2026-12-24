"""a_out.py TREE: my own take-outs. Each comparison of print_image, split into its smallest parts, and each call goes out in turn; the kept test must fail."""
import ast, subprocess, sys, shutil, tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
T=Path(sys.argv[1]); C="compiler/m2/machine/calls.py"; E="compiler/m2/machine/a1_emit.py"; K="compiler/m2/development/writer_refusal.py"
src=(T/C).read_text()
def cut(text,node,new):
    lines=text.splitlines(True); a=sum(map(len,(l.encode() for l in lines[:node.lineno-1])))+node.col_offset; b=sum(map(len,(l.encode() for l in lines[:node.end_lineno-1])))+node.end_col_offset
    r=text.encode(); return (r[:a]+new.encode()+r[b:]).decode()
out=[]
f,=[n for n in ast.walk(ast.parse(src)) if isinstance(n,ast.FunctionDef) and n.name=="print_image"]
for n in ast.walk(f):
    if isinstance(n,ast.Call) and getattr(n.func,"id","")=="require" and n.args[1].value!="Print late lines":
        test=n.args[0]; out.append((n.args[1].value,C,cut(src,test,"True")))
        for part in test.values if isinstance(test,ast.BoolOp) and isinstance(test.op,ast.And) else []: out.append((n.args[1].value+": one side of and",C,cut(src,part,"True")))
        # each word of a compared list on its own: the wanted value takes the read one's place, by dropping it on both sides
for a,b,w in [('row[8], *row[:3]','name, occ, name + "." + occ, literal',None)]:
    left,right=["row[8]","row[0]","row[1]","row[2]"],["name","occ",'name + "." + occ',"literal"]
    for i in range(4): out.append(("Print sites: word "+right[i],C,src.replace(a,", ".join(left[:i]+left[i+1:])).replace(b,", ".join(right[:i]+right[i+1:]))))
if "row[3], row[9:16]" in src:
    out.append(("Print sites: operation",C,src.replace("row[3], row[9:16]","row[9:16]").replace("op.upper(), [\"NULL\"","[\"NULL\"")))
    out.append(("Print sites: other columns",C,src.replace("row[3], row[9:16]","row[3]").replace(', ["NULL", "0", "0", str(cell), "NULL", "NULL", "0"]',"")))
    out.append(("grounds",C,src.replace("image[16:18] == [str(faults + len(grounds)), edition[1:]]","image[17] == edition[1:]")))
    out.append(("edition",C,src.replace("image[16:18] == [str(faults + len(grounds)), edition[1:]]","image[16] == str(faults + len(grounds))")))
out.append(("entry only",C,src.replace("image[2:4]] == [entry, binder]","image[2:3]] == [entry]")))
out.append(("binder only",C,src.replace("image[2:4]] == [entry, binder]","image[3:4]] == [binder]")))
for p in (C,E):
    t=(T/p).read_text()
    for n in ast.walk(ast.parse(t)):
        if isinstance(n,ast.Expr) and isinstance(n.value,ast.Call) and ast.unparse(n.value.func).endswith("print_image"): out.append((f"call at {p}:{n.lineno}",p,cut(t,n,"pass")))
def one(x):
    what,p,t=x; assert t!=(T/p).read_text(),what
    with tempfile.TemporaryDirectory() as d:
        shutil.copytree(T/"compiler",Path(d)/"compiler",ignore=shutil.ignore_patterns("__pycache__","tests")); (Path(d)/p).write_text(t)
        q=subprocess.run([sys.executable,"-B",str(Path(d)/K)],capture_output=True,text=True)
        return ("seen    " if q.returncode==1 and "late word" in q.stdout else "NOT SEEN")+" "+what+" | "+(q.stdout.strip().splitlines() or [q.stderr[-200:]])[-1]
with ThreadPoolExecutor(3) as e: print(*e.map(one,out),sep="\n")
