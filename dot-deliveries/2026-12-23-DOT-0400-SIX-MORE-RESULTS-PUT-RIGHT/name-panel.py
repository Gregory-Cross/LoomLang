"""Frozen deterministic shape-valid graph/name census and exact malformed controls."""
import copy,hashlib,importlib.util,json,random,sys,collections,pathlib
P=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(P/'0374'))
import notation as E
def mod(name,path):
 sp=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
N=mod('nested_compact',P/'0379/notation.py')
O=mod('old',P/'0374/original-notation.py')
Q=mod('peer',P/'0374/peer-notation.py')
NP=mod('peer_nc',P/'0379/peer-notation.py')
A=['','end','rule','entry','def','root','rules','orphan','order','const','choice','import','read','lit','literal','add','sub','compare','tuple','make','choose','get','length','let','call','again','comparebranch','else','var','con','@','!','~','&','%','%',':',',','(',')','[',']','{','}','->','-','+','5','007','abc','_','space here',' leading','trailing ','\t','\r','\n','\x00','\x01','\x7f','\x0b','\x0c','\x1c','\x1d','\x1e','\x85','\u2028','\u2029','\u00a0','\u200b','\u202e','é','e\u0301','中文','Ω','مرحبا','🦝','𝔄','\\','"','""',"'",'#','a.b','a%20b','<end>','u0','sites','definitions','a'*300]
A=list(dict.fromkeys(A))
def frozen(g):
 # Independent oracle: tag exact types and preserve site/definition order separately.
 def val(x):
  if type(x)is dict:return ['object',[[k,val(x[k])]for k in sorted(x)]]
  if type(x)is list:return ['array',[val(y)for y in x]]
  return [type(x).__name__,x]
 return (val(g),tuple(g['definitions']),tuple((d,tuple(x['sites']))for d,x in g['definitions'].items()))
def hashv(v):return hashlib.sha256(json.dumps(v,ensure_ascii=True,separators=(',',':')).encode()).hexdigest()
def sha(t):return hashlib.sha256(t.encode()).hexdigest()
def gdraw(i,r):
 # Draw distinct roles without using writer syntax as oracle. Alternate all shape constructors, including diagnostic graph shapes.
 def atom():
  if r.random()<.75:return r.choice(A)
  return ''.join(chr(r.choice([r.randrange(0,0xd800),r.randrange(0xe000,0x110000)]))for _ in range(1+r.randrange(4)))
 def several(n):
  z=[]
  while len(z)<n:
   s=atom()
   if s not in z:z.append(s)
  return z
 d,f=several(2);p,q=several(2);ch=atom();lab=atom();v=atom();sites=several(12);s,a,b,c,j,k,l,m,n,t,u,w=sites
 R={a:['local',d+'.'+p],b:['literal',lab],c:['case',ch,0,b],j:['local',d+'.'+s+'.b0'],k:['literal',lab],l:['local',d+'.'+s],m:['literal',lab],n:['local',d+'.'+p],t:['literal',lab],u:['literal',lab],w:['literal',lab]}
 typ=i%10
 if typ==0:R[s]=['prim','add',[a,a]];live=[s,a]
 elif typ==1:R[s]=['tuple',[a,b,m]];live=[m,s,a,b]
 elif typ==2:R[s]=['case_of',c,ch,[[1,j],[0,k]],a];live=[s,c,j,b,k,a]
 elif typ==3:R[s]=['let',a,l];live=[s,l,a]
 elif typ==4:R[s]=['get',a,b];live=[b,s,a]
 elif typ==5:R[s]=['length',a];live=[s,a]
 elif typ==6:R[s]=['call',f,[a,b]];live=[s,b,a]
 elif typ==7:R[s]=['case',ch,1,a];live=[a,s]
 elif typ==8:R[s]=['prim','compare',[a,b]];live=[s,a,b]
 else:R[s]=['tuple',[a,b]];live=[s,b,a,n] # orphan preserved
 r.shuffle(live);D={'root':s,'sites':{x:R[x]for x in live},'parameters':[p]}
 fs1,fs2=several(2);F={'sites':{fs2:['literal',lab],fs1:['local',f+'.r0.'+v]},'rules':[{'body':fs1,'patterns':[['con',ch,0,[['con',ch,1,[['var',v]]]]],['var',q]]},{'body':fs2,'patterns':[['var',p],['var',q]]}],'parameters':several(2)}
 defs={d:D,f:F}if i%2 else {f:F,d:D}
 return {'definitions':defs,'entry':d}
forms=[('explicit',E.inverse,lambda t:E.parse(t,graph_only=True)[0]),('compact',N.emit_compact,N.parse_compact),('nested',N.emit_nested,N.parse_nested)]
def classify(fn,g):
 try:t=fn.inverse(g);h=fn.parse(t,graph_only=True)[0];return 'same'if frozen(g)==frozen(h)else'changed'
 except Exception as e:return 'refused:'+type(e).__name__+':'+str(e)[:200]
def tiny(role,x):
 d='main';s='s';p='p';lab='one';ch='c'
 if role=='definition':d=x
 if role=='parameter':p=x
 if role=='site':s=x
 if role=='literal':lab=x
 if role=='choice':ch=x
 nodes={s:['local',d+'.'+p]}
 if role=='literal':nodes[s]=['literal',lab]
 if role=='choice':nodes={s:['case',ch,0,'z0'],'z0':['local',d+'.'+p]}
 D={'parameters':[p],'root':s,'sites':nodes}
 if role=='variable':
  F={'parameters':['p'],'rules':[{'patterns':[['var',x]],'body':'v'}],'sites':{'v':['local','f.r0.'+x]}}
  return {'entry':d,'definitions':{d:D,'f':F}}
 return {'entry':d,'definitions':{d:D}}
def main():
 out=P/'NAME-RUNS.jsonl';r=random.Random(4007423);summary=collections.Counter();fail=[]
 with out.open('w')as log:
  for i in range(5000):
   g=gdraw(i,r);row={'i':i,'shape':i%10,'graph':hashv(frozen(g))}
   for name,emit,parse in forms:
    try:
     t=emit(g);h=parse(t);assert frozen(h)==frozen(g);assert emit(h)==t
     row[name]={'sha256':sha(t),'bytes':len(t.encode()),'equal':True};summary[name]+=1
    except Exception as e:
     row[name]={'error':str(e)};fail.append((i,name,str(e),g))
   log.write(json.dumps(row,ensure_ascii=True,separators=(',',':'))+'\n')
 # Every fixed name × role; old and peer code only, no assumptions from new parser.
 small=[]
 for x in A:
  for role in ('definition','parameter','site','literal','choice','variable'):
   g=tiny(role,x);row={'role':role,'name':x,'old':classify(O,g),'peer':classify(Q,g),'new':{}}
   for name,emit,parse in forms:
    try:row['new'][name]=frozen(parse(emit(g)))==frozen(g)
    except Exception as e:row['new'][name]='refused:'+str(e)
   small.append(row)
 (P/'NAME-CLASS.json').write_text(json.dumps(small,ensure_ascii=True,indent=1)+'\n')
 # Exact malformed schema tests and duplicate JSON with locations.
 g=tiny('site','s');bad=[]
 def change(name,fn):
  z=copy.deepcopy(g);fn(z,z['definitions']['main'],z['definitions']['main']['sites']);bad.append((name,z))
 change('extra-local-member',lambda a,b,c:c['s'].append(1))
 change('wrong-type-bool',lambda a,b,c:c.update(s=['case','c',True,'s']))
 change('string-case-number',lambda a,b,c:c.update(s=['case','c','0','s']))
 change('extra-arm',lambda a,b,c:c.update(s=['case_of','s','c',[[0,'s','x']],None]))
 change('extra-graph-key',lambda a,b,c:a.update(guard_mode='x'))
 change('root-and-rules',lambda a,b,c:b.update(rules=[]))
 change('extra-rule-key',lambda a,b,c:(b.pop('root'),b.update(rules=[{'patterns':[],'body':'s','conditions':[]}])) )
 change('two-subpatterns',lambda a,b,c:(b.pop('root'),b.update(rules=[{'patterns':[['con','c',0,[['var','a'],['var','b']]]],'body':'s'}])))
 change('unknown-pattern',lambda a,b,c:(b.pop('root'),b.update(rules=[{'patterns':[['unknown','a']],'body':'s'}])))
 change('3-and-1-arities',lambda a,b,c:c.update(s=['tuple',['a','b']],a=['prim','add',['x','y','z']],b=['prim','add',['x']]))
 change('unknown-prim',lambda a,b,c:c.update(s=['prim','tuple',['s','s']]))
 change('nested-parameters-not-array',lambda a,b,c:b.update(parameters={'p':0}))
 change('invalid-utf8-name',lambda a,b,c:c.update(s=['literal','\ud800']))
 change('map-where-sites',lambda a,b,c:b.update(sites=[['s',['literal','one']]]))
 change('unknown-node',lambda a,b,c:c.update(s=['mystery','s']))
 change('wrong-case-else',lambda a,b,c:c.update(s=['case_of','s','c',[],False]))
 change('extra-call-member',lambda a,b,c:c.update(s=['call','main',['s'],['guard']]))
 change('literal-number',lambda a,b,c:c.update(s=['literal',5]))
 diagnostics=[]
 for k,z in bad:
  row={'case':k,'graph':z,'refusals':{}}
  for name,emit,_ in forms:
   try:emit(z);row['refusals'][name]='ACCEPTED'
   except Exception as e:row['refusals'][name]=str(e)
  diagnostics.append(row)
 duplicate=b'{"entry":"main","definitions":{"main":{"parameters":["p"],"root":"s","sites":{"s":["local","main.p"],"s":["literal","one"]}}}}'
 try:E.load(duplicate);dup='ACCEPTED'
 except ValueError as e:dup=str(e)
 for num in ('-1','+1','1_0','007','١'):
  tests={'explicit':'entry main\ndef main(p) root s\n s = make(c,'+num+',z)\n z = literal one\nend\n','nested':'entry main\ndef main(p) root\n @s!make(c,'+num+',@z!lit(one))\nend\n','compact':'entry main\ndef main(p) root\n !z:v:one !s:c:c:'+num+'\nend\n'}
  row={'case':'bad numeral '+num,'refusals':{}}
  for name,_,parse in forms:
   try:parse(tests[name]);row['refusals'][name]='ACCEPTED'
   except Exception as e:row['refusals'][name]=str(e)
  diagnostics.append(row)
 for term in ('\x85','\u2028','\u2029','\x0b','\x1c','\r'):
  row={'case':'hidden line '+repr(term),'refusals':{}}
  text='entry main\ndef main(p) root s\n # comment'+term+' s = literal one\nend\n'
  try:E.parse(text,graph_only=True);row['refusals']['explicit']='ACCEPTED'
  except Exception as e:row['refusals']['explicit']=str(e)
  diagnostics.append(row)
 # peer and new explicit ambiguity separator: two binders resolve to same identity f.r0.b0.
 z={'entry':'m','definitions':{'m':{'parameters':['x'],'root':'s','sites':{'s':['local','m.x']}},'f':{'parameters':['p'],'rules':[{'patterns':[['var','b0']],'body':'r0'}],'sites':{'r0':['case_of','a','c',[[0,'b']], 'c'],'a':['local','f.r0.b0'],'b':['literal','one'],'c':['literal','one']}}}}
 txt=E.inverse(z)
 try:E.parse(txt,external_pool=True);bc='ACCEPTED'
 except Exception as e:bc=str(e)
 (P/'MALFORMED-CONTROLS.json').write_text(json.dumps({'cases':diagnostics,'duplicate_json':duplicate.decode(),'duplicate_result':dup,'binder_collision':bc},ensure_ascii=True,indent=1)+'\n')
 fail.extend([('fixed',r)for r in small if not all(v is True for v in r['new'].values())])
 fail.extend([('malformed',r)for r in diagnostics if any(v=='ACCEPTED'for v in r['refusals'].values())])
 if dup=='ACCEPTED'or bc=='ACCEPTED':fail.append(('duplicate/binder',dup,bc))
 (P/'NAME-FAILURES.json').write_text(json.dumps(fail,ensure_ascii=True,indent=1)+'\n')
 print('drawn exact',dict(summary),'fixed',len(small),'old',collections.Counter(r['old'].split(':')[0]for r in small),'peer',collections.Counter(r['peer'].split(':')[0]for r in small),'malformed',len(diagnostics),'fail',len(fail),flush=True)
 return bool(fail)
if __name__=='__main__':sys.exit(main())
