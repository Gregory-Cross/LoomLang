"""Emitter invoked only as corpus producer; reader never imports it."""
import ast,collections,hashlib,json,pathlib,random,re,sys
import reader,cutter
P=pathlib.Path;root=P(sys.argv[1]);out=P(sys.argv[2]);sys.path.insert(0,str(root/'compiler/m2/machine'));import a1_emit
h=lambda b:hashlib.sha256(b).hexdigest()
def fresh_draw(i):
 r=random.Random(i);n=r.randrange(2,100);b=r.randrange(0,50);p={'x':n,'y':b,'e':['tuple',[]],'none':['case','option',2,0,'e']}
 # Each includes an ordinary call, and some have a let or a branch.
 sites={'a':['local','d.p'],'b':['literal','y'],'call':['call','g',['a','b']]};root='call';g={'ax':['local','g.x'],'by':['local','g.y'],'op':['prim',r.choice(['add','sub','compare']),['ax','by']]}
 if i%3==0:sites.update({'body':['local','d.bind'],'bind':['let','call','body']});root='bind'
 return dict(batch='draw',start=str(i),context=dict(admission='A0',admission_map='M0',build='B0',descriptors=dict(canonical='K0',hash='H0',profile='a3b-pair'),export='b',program='P0',schedule='no-external-interruption',scope='serial-root'),pool=p,admissions={'h':'x'},offered=['h'],grant={'W':20000,'C':2000},declarations=[],selection=['d','call',1],builtin_pool=['e','none'],program=dict(entry='d',definitions={'d':dict(parameters=['p'],root=root,sites=sites),'g':dict(parameters=['x','y'],root='op',sites=g)}))
def draws():
 prev=list(root.glob('dot-deliveries/*0536*/experiment.py'))
 if prev:
  raw=prev[0].read_bytes();assert h(raw)=='47d3701af11b544bb606a0a05fd1d5139af981fb8ed85e73ba1728ad62216c5a'
  ns={'random':random};mod=ast.parse(raw);fn=next(x for x in mod.body if isinstance(x,ast.FunctionDef) and x.name=='draw');exec(compile(ast.Module(body=[fn],type_ignores=[]),'draw','exec'),ns);return ns['draw'], 'prior draw'
 return fresh_draw,'fresh draw (prior exact file unavailable)'
def no_rules(d):
 try:return not any('rules'in x for x in d['program']['definitions'].values())
 except (KeyError,TypeError,AttributeError):return False
def mutate(t,k):
 if k==0:return t.replace('#include "a1.h"','#include "a2.h"',1)
 if k==1:return '/* injected comment */\n'+t
 if k==2:return '@'+t
 if k==3:
  m=re.search(r'(?m)^ticket loom_a1_tickets.*?;$',t);return t[:m.end()]+'\n'+m[0]+t[m.end():]
 if k==4:return t.replace(',ENTRY,',',LITERAL,',1)
 if k==5:
  m=re.search(r'(?m)^(if\(!a1_step\(r,&f,\d+\)\) goto stop;\n)(if\(!a1_step\(r,&f,\d+\)\) goto stop;\n)',t)
  if m:return t[:m.start()]+m[2]+m[1]+t[m.end():]
  m=re.search(r'(?m)^if\(!a1_step\(r,&f,0\)\) goto stop;$',t);return t[:m.end()]+'\n'+m[0]+t[m.end():]
 if k==6:return t.replace(',false)) return',',true)) return',1)
 if k==7:return t.replace('goto stop;','goto body;',1)
 if k==8:
  m=re.search(r'(?m)^if\(!a1_project\(r\)\).*$',t);return t[:m.start()]+'(void)0;'+t[m.end():]
 if k==9:
  m=re.search(r'(?m)(^static const image \w+=\{")([0-9a-f]{64})',t);return t[:m.start(2)]+('0' if m[2][0]!='0' else '1')+t[m.start(2)+1:]
 if k==10:return t.replace('goto stop;','gotostop;',1)
def stage(b,d):
 try:w,e=cutter.cut(b);assert cutter.join(w,e)==b
 except Exception as e:return 'CUT',str(e),None
 try:m=reader.parse(b)
 except Exception as e:return 'PARSE',str(e),None
 try:reader.bind_source(d,m)
 except Exception as e:return 'SOURCE',str(e),None
 try:reader.body_check(m)
 except Exception as e:return 'BODY',str(e),None
 return 'STRUCTURAL','',m
def main():
 draw,name=draws();print(name,flush=True);counts=collections.Counter();base=[];fail=collections.Counter();ledger=[]
 items=[('stored',p.stem,p.read_bytes()[:-1]) for p in sorted((root/'compiler/m2/editions/E3/tests/documents').glob('*.json'))]+[('drawn',str(i),(json.dumps(draw(i),ensure_ascii=False,separators=(',',':'))+'\n').encode()) for i in range(500)]
 for panel,n,b in items:
  counts[panel,'offered']+=1
  try:d=json.loads(b)
  except Exception:counts[panel,'malformed JSON']+=1;continue
  if not no_rules(d):counts[panel,'outside rules/missing program']+=1;continue
  counts[panel,'shape']+=1
  try:t=a1_emit.emit(b,'production')[0]
  except Exception as e:counts[panel,'no text']+=1;ledger.append((panel,n,h(b),'-','NO TEXT',type(e).__name__));continue
  counts[panel,'text']+=1;v,why,m=stage(t,d);counts[panel,v]+=1
  if v!='CUT':counts[panel,'roundtrip']+=1
  reason=(why or '').replace('\n',' ')[:150]
  if why:fail[panel,v,reason]+=1
  ledger.append((panel,n,h(b),h(t),v,reason))
  if m and len(base)<6 and all(mutate(t.decode(),k)!=t.decode() for k in range(11)):base.append((n,d,t))
 print('counts',repr(sorted(counts.items())),flush=True);print('reasons',repr(fail.most_common(20)),flush=True)
 # Only compact per-input public names and status/reason, no record content.
 for i in range(0,len(ledger),250):
  (out/f'panel-{i//250+1}.tsv').write_text('\n'.join('\t'.join(x) for x in ledger[i:i+250])+'\n')
 faults=[]
 for n,d,t in base:
  for k in range(11):
   z=mutate(t.decode(),k).encode();v,why,_=stage(z,d);faults.append((n,k,h(t),h(z),v,why[:100]))
 (out/'faults.json').write_text(json.dumps(faults,indent=2)+'\n');print('faults',collections.Counter(x[4] for x in faults),len(faults),flush=True)
if __name__=='__main__':main()
