"""twelve.py TREE DOT0597 CHECKER K/N : thirteen slips in the emitter's plan, each in a copy of the emitter in memory, and who notices.

TREE: main at 8ba9ad83 with the eight patches of last-lines-four. DOT0597: its delivery folder. CHECKER: c/checker of guards-last-lines.
Nothing that is printed here is compiled or run. For each slip, over edition 4's set and the 101 starts of a1_hand.json:
  own      programs whose text the slip would change, and how many of them the emitter's own checks refuse
  the rest with those checks taken out, on the texts that differ from the healthy one:
  writer   the text isn't the one that 0597 plans and writes
  walk     0597's walk over cells, on the plan that its own reader takes from the text (reader: that reader already says no)
  one      the mended one-start checker: no at the text, or yes with another record than for the healthy text (drawn: at most LOOK of them)"""
import importlib.machinery,importlib.util,sys,json,time,collections,dataclasses,pathlib
sys.dont_write_bytecode=True;sys.setrecursionlimit(10000)
T,D,G=sys.argv[1:4];part,parts=map(int,sys.argv[4].split('/'));LOOK=24
mods=('rule_reader','invariants','rule_machine','rule_printer','machine0553','e4math','cutter')
sys.path.insert(0,G);import checker as one
for m in mods:sys.modules.pop(m,None)
sys.path[:0]=[D+'/independent',D]
from source_plan import build,presentation_order
from canonical_writer import write
from plan_walk import certify
from rule_reader import parse
M=pathlib.Path(T)/'compiler/m2/machine';sys.path.insert(0,str(M))
NAMES=('a1_emit','a2_subject','calls','arms','choices','shared','a2_export','call_twins')
def emitter(edits=(),after=None,checks=True):
 """A fresh emitter with these texts put in place of others, and `after` applied to the nodes that _resolve gives."""
 for n in NAMES:sys.modules.pop(n,None)
 src={n:(M/f'{n}.py').read_text(encoding='utf-8') for n in {f for f,_,_ in edits}}
 for f,a,b in edits:
  assert src[f].count(a)==1,(f,a,src[f].count(a));src[f]=src[f].replace(a,b)
 class Find:
  def find_spec(self,name,path=None,target=None):
   if name in src:
    l=importlib.machinery.SourceFileLoader(name,str(M/f'{name}.py'));l.get_code=lambda _,s=src[name],p=str(M/f'{name}.py'):compile(s,p,'exec')
    return importlib.util.spec_from_file_location(name,M/f'{name}.py',loader=l)
 f=Find();sys.meta_path.insert(0,f)
 try:import a1_emit,calls,arms,shared,a2_export
 finally:sys.meta_path.remove(f)
 if after:
  old=calls._resolve
  def new(w,t):
   d,n,o=old(w,t);return d,after(d,n,calls),o
  calls._resolve=new
 if not checks:
  for m,ns in ((calls,('verify_order','form','print_check','verify_definition','print_roots','print_first','check_choices')),(arms,('check_source',)),(shared,('check',))):
   for n in ns:setattr(m,n,lambda *a,**k:None)
 a2_export.export=lambda *a:(None,'left out')
 return a1_emit
rep=dataclasses.replace
def swap_ops(d,n,c):x={'shl':'shr','shr':'shl'};return tuple(rep(i,op=x.get(i.op,i.op)) for i in n)
def outer(d,n,c):return tuple(rep(i,binding=0,binder_site=0) if i.op=='local' and i.binder_site else i for i in n)
def target(d,n,c):
 def other(k):return next((j for j in range(len(d)-1,-1,-1) if j!=k and len(d[j].parameters)==len(d[k].parameters)),k)
 return tuple(rep(i,callee=other(i.callee)) if i.op=='call' else i for i in n)
def backwards(d,n,c):
 n=list(n)
 for i,x in enumerate(n):
  if x.op=='rules':
   n[i]=rep(x,args=x.args[::-1],heads=x.heads[::-1])
   for k,j in enumerate(n[i].args,1):n[j]=rep(n[j],position=k)
 return tuple(n)
SLIPS=[
 ('the two operands of a sub change places',[('calls','    return item[2] if item[0] in {"prim", "call"} else ()','    return (item[2][::-1] if item[:2]==["prim","sub"] else item[2]) if item[0] in {"prim", "call"} else ()')],None),
 ('shl and shr are mixed up',[],swap_ops),
 ('a read of a let or arm variable takes the first parameter',[],outer),
 ('literals listed in the order of their numbers, not as written',[('calls','    return [number[name, occ] for name, definition in program["definitions"].items()\n            for occ, item in definition["sites"].items() if item[0] == "literal"]','    return sorted(number[name, occ] for name, definition in program["definitions"].items()\n            for occ, item in definition["sites"].items() if item[0] == "literal")')],None),
 ('rules tried from the last to the first',[],backwards),
 ('an arm gets its place as its number',[('calls','alternatives = tuple(j for j, _ in item[3])','alternatives = tuple(range(len(item[3])))')],None),
 ('temporaries are named from t0',[('calls','for j in range(1, definition.cells - first + 1)','for j in range(definition.cells - first)')],None),
 ('parameters released from the first to the last at the end',[('calls','code.extend(("release", j) for j in reversed(range(parameters)))','code.extend(("release", j) for j in range(parameters))')],None),
 ('no call in last place is handed over',[('calls','e3, last = profile in E3_PROFILES, profile in E4_PROFILES','e3, last = profile in E3_PROFILES, False')],None),
 ('a call goes to another definition with as many parameters',[],target),
 ('the second visit of a shared operand counts for itself',[('shared','same=at[node.definition, written[node.definition][node.occ]]','same=0')],None),
 ('an analysis at the end of a let is no screened operand',[('arms','                    while nodes[operand].op == "let":\n                        operand = nodes[operand].args[1]\n','')],None),
 ('sites under a rule that no call can reach count as live',[('arms','        if always(head):\n            break\n','')],None)]
tests=pathlib.Path(T)/'compiler/m2'
docs=[x+b'\n' for x in (tests/'editions/E4/tests/starts.jsonl').read_bytes().split(b'\n')[:-1]]
docs+=[(json.dumps(x['start'],ensure_ascii=False,separators=(',',':'))+'\n').encode() for x in json.loads((tests/'development/a1_hand.json').read_text(encoding='utf-8'))]
def text(e,raw):
 try:return e.emit(raw,'production')[0]
 except Exception as x:return x
def main():
 base=emitter();good=[text(base,r) for r in docs]
 keep=[i for i,t in enumerate(good) if type(t) is bytes and b'root(run *r) { (void)r;' not in t]
 if part==0:
  c=collections.Counter()
  for i in keep:
   m=build(json.loads(docs[i]),screened=True);c['writer yes' if good[i] in (write(m),write(presentation_order(good[i],m))) else 'writer NO']+=1
   try:certify(parse(good[i]));c['walk yes']+=1
   except Exception:c['outside the walk']+=1
  print('healthy:',len(docs),'starts,',len(keep),'texts that run;',dict(c),flush=True)
 for k,(title,edits,after) in enumerate(SLIPS):
  if k%parts!=part:continue
  t0=time.time();bare=emitter(edits,after,False);bad={}
  for i in keep:
   t=text(bare,docs[i])
   if t!=good[i]:bad[i]=t
  crash=sum(type(t) is not bytes for t in bad.values());full=emitter(edits,after);own=0;why=collections.Counter()
  for i in bad:
   t=text(full,docs[i])
   if type(t) is not bytes:own+=1;why[str(t)[:32]]+=1
  c=collections.Counter()
  for i,t in bad.items():
   if type(t) is not bytes:continue
   c['texts']+=1;d=json.loads(docs[i])
   try:c['writer']+=t not in (write(m:=build(d,screened=True)),write(presentation_order(t,m)))
   except Exception:c['writer']+=1
   try:certify(parse(good[i]))
   except Exception:c['outside the walk']+=1;continue
   try:p=parse(t)
   except Exception:c['0597 reader']+=1;continue
   try:certify(p)
   except KeyError:c['walk ends in a KeyError, no judgement']+=1
   except Exception as x:c['walk']+=1;why['walk: '+str(x)[-34:]]+=1
  look=[i for i,t in bad.items() if type(t) is bytes];look=look[::max(1,len(look)//LOOK)][:LOOK]
  for i in look:
   d=json.loads(docs[i]);y,r=one.examine(good[i],d,'linked-exact',20000);z,s=one.examine(bad[i],d,'linked-exact',20000)
   if not y:c['one: outside, '+('YES for the changed text' if z else 'no for both')]+=1
   elif not z:c['one: no']+=1;why['one: '+s.decode()[6:46]]+=1
   else:c['one: another record' if r!=s else 'one: YES, same record']+=1
  print(f'{k+1:2} {title}: {len(bad)} programs change, own checks refuse {own}'+(f', {crash} give no text even without checks' if crash else '')+f'; of {c.pop("texts",0)} texts writer no {c.pop("writer",0)}, its reader no {c.pop("0597 reader",0)}, walk no {c.pop("walk",0)}; {dict(c)} | {dict(why.most_common(6))} | {time.time()-t0:.0f}s',flush=True)
if __name__=='__main__':main()
