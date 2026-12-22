"""Syntactic inventory of comparison/condition/assert/check-call sites, no execution."""
import ast,csv,pathlib,json
p=pathlib.Path(__file__).resolve().parents[1]
listed=json.loads((p/'public-inputs.json').read_text())['files']
rows=[]
def name(n):
 if isinstance(n,ast.Name): return n.id
 if isinstance(n,ast.Attribute): return n.attr
 return ''
for f in listed:
 path=f['path']
 if not path.endswith('.py') or '/development/' not in path:continue
 t=ast.parse((p/'inputs'/path).read_text())
 class Census(ast.NodeVisitor):
  scope=['<module>']
  def visit_FunctionDef(self,n):
   self.scope.append(n.name);self.generic_visit(n);self.scope.pop()
  def generic_visit(self,n):
   if isinstance(n,(ast.Assert,ast.Compare,ast.If,ast.IfExp)):
    rows.append((path,'.'.join(self.scope),n.lineno,n.col_offset,type(n).__name__))
   elif isinstance(n,ast.Call) and name(n.func) in ('require','need','same','wrong','reject','report','judge','check','ask','refusal','refused','outcome'):
    rows.append((path,'.'.join(self.scope),n.lineno,n.col_offset,'call '+name(n.func)))
   super().generic_visit(n)
 Census().visit(t)
with (p/'delivery'/'CHECK-SITES.tsv').open('w',newline='',encoding='utf-8') as f:
 w=csv.writer(f,delimiter='\t',lineterminator='\n');w.writerow(('source','function','line','column','kind'));w.writerows(sorted(rows))
print(len(rows),'syntactic sites in listed development Python sources; branches/checks counted as syntax, not executed cases')
