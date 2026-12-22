"""Read-only static inventory, no import or execution of repository modules."""
import ast, csv, pathlib, json
from collections import Counter
root=pathlib.Path(__file__).resolve().parents[1]
inputs=json.loads((root/"public-inputs.json").read_text())["files"]
out=pathlib.Path(__file__).resolve().parent
inventory=[]
literals=[]
for f in inputs:
 p=f["path"]
 if not p.endswith(".py") or "/development/" not in p: continue
 t=ast.parse((root/"inputs"/p).read_text(encoding="utf-8"))
 def label(c):
  if isinstance(c,ast.Name): return c.id
  if isinstance(c,ast.Attribute): return label(c.value)+"."+c.attr
  return type(c).__name__
 # every assertion/comparison site, syntactic group only. Never copy mutation data or payload.
 for node in ast.walk(t):
  if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)):
   direct=list(ast.walk(node))
   inventory.append((p,node.name,node.lineno,node.end_lineno,
      sum(isinstance(x,ast.Assert) for x in direct),
      sum(isinstance(x,ast.Compare) for x in direct),
      sum(isinstance(x,ast.Call) and (label(x.func).endswith(".require") or label(x.func) in ("require","need","same","reject","wrong","report","judge")) for x in direct)))
 for node in t.body:
  if isinstance(node,(ast.Assign,ast.AnnAssign)):
   names=[x.id for x in (node.targets if isinstance(node,ast.Assign) else [node.target]) if isinstance(x,ast.Name)]
   v=node.value
   if isinstance(v,(ast.List,ast.Tuple,ast.Set,ast.Dict)):
    entries=v.values if isinstance(v,ast.Dict) else v.elts
    unpack=any(isinstance(x,ast.Starred) or x is None for x in entries) or (isinstance(v,ast.Dict) and any(k is None for k in v.keys))
    literals.append((p,",".join(names),node.lineno,len(entries), "includes expansion" if unpack else "syntax only"))
with (out/"SOURCE-FUNCTIONS.tsv").open("w",newline="",encoding="utf8") as stream:
 w=csv.writer(stream,delimiter="\t",lineterminator="\n")
 w.writerow(["source","function","line_start","line_end","assert_nodes_in_subtree","comparison_nodes_in_subtree","named_check_calls_in_subtree"]);w.writerows(sorted(inventory))
with (out/"LITERAL-COUNTS.tsv").open("w",newline="",encoding="utf8") as stream:
 w=csv.writer(stream,delimiter="\t",lineterminator="\n")
 w.writerow(["source","names","line","literal_entries","qualification"]);w.writerows(sorted(literals))
print("python AST only",len(inventory),"function definitions;",len(literals),"top-level literal containers")
print("No source execution; nested subtree counts overlap. No test or mutation run.")
