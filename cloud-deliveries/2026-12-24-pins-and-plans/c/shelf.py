"""shelf.py TREE DOT0597 CHECKER : the shelf's programs, both inputs, editions 3 and 4: writer against emitter, and seconds of each and of the one-start checker."""
import sys,json,time,importlib.util,pathlib,collections
sys.dont_write_bytecode=True;T,D,G=sys.argv[1:4];sys.path.insert(0,G);import checker as one
for m in ('rule_reader','invariants','rule_machine','rule_printer','machine0553','e4math','cutter'):sys.modules.pop(m,None)
sys.path[:0]=[D+'/independent',D,T+'/compiler/m2/machine']
import a1_emit
from source_plan import build,presentation_order
from canonical_writer import write
s=importlib.util.spec_from_file_location('shelfrun',T+'/examples/run.py');R=importlib.util.module_from_spec(s);s.loader.exec_module(R)
E=pathlib.Path(T)/'examples';c=collections.Counter();w=0
for row in json.loads((E/'catalogue.json').read_text()):
 p=E/row['name'];t,_=R.read(p/'program.json',row['program_sha256']);aa,_=R.read(p/'answers.json',row['answers_sha256']);line=[]
 for a in aa:
  x,_=R.read(p/a['input'],a['sha256'])
  for ed in ('a3b-pair','a4-pair'):
   if ed=='a3b-pair' and row.get('profile')=='a4-pair':continue
   d,_,_=R.make_start(t,row['kind'],x,ed);raw=R.raw(d)
   try:text=a1_emit.emit(raw,'production')[0]
   except Exception as x_:c['no text']+=1;line.append('no text: '+str(x_)[:50]);continue
   b=time.perf_counter();m=build(json.loads(raw),screened=True);ok=text in (write(m),write(presentation_order(text,m)));g=time.perf_counter()-b;w=max(w,g);c['yes' if ok else 'NO']+=1
   if ed=='a4-pair':
    b=time.perf_counter();y,r=one.examine(text,d,'ordinary',60000);line.append(f'writer {g:.2f}s; one start {"yes" if y else r.decode()[:60]} {time.perf_counter()-b:.1f}s')
 print(row['name'],line,flush=True)
print(dict(c),f'longest plan+write {w:.2f}s')
