"""Rule-focused controlled compiler-output and projected-record mistakes, not native helper mutants."""
import sys,pathlib,json,re,hashlib,collections,copy
q=pathlib.Path(sys.argv[1]);src=q/'inputs';sys.path.insert(0,str(src/'compiler/m2/machine'));import a1_emit
import draw,rule_reader,rule_machine
sha=lambda b:hashlib.sha256(b).hexdigest()
def edit(b,pattern,new):return re.sub(pattern,new,b,count=1,flags=re.M)
F=[
 ('wrong first tag',rb'(static const struct case_tag tags_\d+\[\]=\{\{\d+,)(\d+)',lambda m:m[1]+str(int(m[2])+1).encode()),
 ('wrong choice',rb'(static const struct case_tag tags_\d+\[\]=\{\{)(\d+)',lambda m:m[1]+str(int(m[2])+1).encode()),
 ('swap distinct tag entries',rb'(static const struct case_tag tags_\d+\[\]=\{)(\{\d+,\d+\},)(\{\d+,\d+\},)(\{\d+,\d+\},)',lambda m:m[1]+m[4]+m[3]+m[2]),
 ('wrong tag sentinel',rb'(static const struct case_tag tags_\d+\[\]=\{[^;]*?)\{0,0\}\};',rb'\g<1>{1,0}};'),
 ('head tries depth later',rb'(static const pattern heads_\d+\[\]=\{\{tags_\d+\+\d+,)(\d+)',lambda m:m[1]+str(int(m[2])+1).encode()),
 ('head wrong tag pointer',rb'(static const pattern heads_\d+\[\]=\{\{tags_\d+\+)(\d+)',lambda m:m[1]+str(int(m[2])+1).encode()),
 ('variable wrong name',rb'(,\d+,\d+,")([A-Za-z0-9_.]+)(")',lambda m:m[1]+b'wrong'+m[3]),
 ('variable wrong cell',rb'(\{tags_\d+\+\d+,\d+,)(\d+)(,"[^"]+"\})',lambda m:m[1]+str(int(m[2])+1).encode()+m[3]),
 ('variable not bound',rb'(\{tags_\d+\+\d+,\d+,\d+,)"[^"]+"(\})',rb'\g<1>NULL\2'),
 ('swap head slots',rb'(static const pattern heads_\d+\[\]=\{)(\{[^{}]+\},)(\{[^{}]+\},)',lambda m:m[1]+m[3]+m[2]),
 ('drop head position',rb'(static const pattern heads_\d+\[\]=\{)\{[^{}]+\},',rb'\1'),
 ('duplicate head position',rb'(static const pattern heads_\d+\[\]=\{)(\{[^{}]+\},)',rb'\1\2\2'),
 ('skip matching',rb'^b=a1_match\(r,&f,\d+\); if\(b<0\) goto stop;$',b'b=0;'),
 ('match wrong row',rb'(b=a1_match\(r,&f,)(\d+)',lambda m:m[1]+str(int(m[2])-1).encode()),
 ('ignore mismatch',rb'(b=a1_match\(r,&f,\d+\);) if\(b<0\) goto stop;',rb'\1'),
 ('select instead of match',rb'\ba1_match\(',b'a1_select('),
 ('rule dispatch reversed',rb'if\(b==0\) \{',b'if(b==1) {'),
 ('rule dispatch duplicated',rb'else if\(b==1\) \{',b'else if(b==0) {'),
 ('early release',rb'(b=a1_match\(r,&f,\d+\); if\(b<0\) goto stop;)',rb'if(!a1_release(r,&f,0,false)) return false;\1'),
 ('drop paid call',rb'^if\(!a1_step\(r,&f,\d+\)\) goto stop;\n(?=\{ cell pass)',b''),
]
# Record-level controls represent runtime helper/record faults outside closed text grammar.
R=[
 ('wrong rejected rule',lambda a:a['rejected'][0].__setitem__('rule',99)),
 ('failure depth one too high',lambda a:a['rejected'][0]['failure'].__setitem__('payload_depth',99)),
 ('discarded binding omitted',lambda a:a['rejected'][0].__setitem__('discarded_bindings',[])),
 ('skip header access',lambda a:a['selected']['accesses'].pop(0)),
 ('wrong matched rule',lambda a:a['selected'].__setitem__('rule',99)),
 ('wrong substitution position',lambda a:a['selected']['substitution'][0].__setitem__('parameter_position',99)),
 ('wrong substitution bound',lambda a:a['selected']['substitution'][0].__setitem__('bound_at_prefix',0)),
 ('wrong substitution name',lambda a:a['selected']['substitution'][0].__setitem__('binder','wrong')),
 ('wrong callee activation',lambda a:a.__setitem__('callee_activation',99)),
 ('wrong paying commit',lambda a:a['selected']['substitution'][0]['argument_paid_event'].__setitem__('commit_ordinal',99)),
]
def main():
 bas=[]
 for i in range(100):
  d=draw.draw(i);b=(json.dumps(d,separators=(',',':'))+'\n').encode()
  try:t=a1_emit.emit(b,'production')[0];m=rule_reader.read(t,d);ma=rule_machine.Machine(m,d);e,end,s,n=ma.run();raw=ma.printer.render('ordinary',end,s);bas.append((i,d,t,raw))
  except Exception:continue
 counts=collections.Counter()
 for nm,pat,new in F:
  for i,d,t,raw in bas:
   z=edit(t,pat,new)
   if z==t:continue
   try:rule_reader.read(z,d);result='reader accepts'
   except Exception:result='reader refuses'
   print(nm,i,result,sha(z));counts[result]+=1;break
  else:print(nm,'NOT APPLIED');counts['not applied']+=1
 for nm,f in R:
  applied=False
  for i,d,t,raw in bas:
   rows=[json.loads(x) for x in raw.splitlines()]
   for a in rows:
    if a.get('transition')!='rule-selection' or a['selection']!='matched':continue
    try:f(a)
    except (KeyError,IndexError):continue
    z=b''.join((json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False)+'\n').encode() for x in rows)
    if z==raw and nm!='wrong variable read value without record change':continue
    result='record differs' if z!=raw else 'no observable difference';counts[result]+=1;print(nm,i,result,sha(z));applied=True;break
   if applied:break
  if not applied:print(nm,'NOT APPLIED');counts['not applied']+=1
 print('counts',counts)
if __name__=='__main__':main()
