# my three and the shelf, in the delivery's form: number of lines and of names to invent
import sys,json,pathlib,importlib.util
S=pathlib.Path(sys.argv[1]);sys.path[:0]=['tool',str(S/'dl')];sys.dont_write_bytecode=True
import loomtext as L,short
sp=importlib.util.spec_from_file_location('w',S/'dl/write-shelf.py');w=importlib.util.module_from_spec(sp);sp.loader.exec_module(w)
code=lambda t:sum(1 for l in t.split('\n') if l.strip() and not l.strip().startswith('#'))
def show(n,text):
    doc=L.Program(text).doc; t={k:doc[k] for k in ('declarations','builtin_pool','program','pool')}
    d=t['program']['definitions'];s=w.text(t,99)
    names=sum(len(x['sites']) for x in d.values())+len(t['pool'])
    mine=sum(1 for x in d.values() for v in x['sites'].values() if v[0]=='let')+sum(1 for k in t['pool'] if L.PLAIN.match(k))
    print(f'| {n} | {len(json.dumps(t,indent=2).splitlines())} | {code(s)} | {code(text)} | {names} | {mine} |')
print('| Program | JSON, one entry a line | 0622 | this text | names to invent in 0622 | here |\n|---|---:|---:|---:|---:|---:|')
for p in ('sum','check','table'):show(p,pathlib.Path(f'programs/{p}.loom').read_text())
for i in range(1,16):show(f'shelf {i:02}',pathlib.Path(f'shelf/{i:02}-p.loom').read_text())
