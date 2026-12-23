"""Bound old reference controls for fail-closed gate, plus seeded small graphs."""
import pathlib,json,copy,sys,random,collections,subprocess,tempfile
from audit import *
import suggest as Q
from reference_run import run,wire,sha
P=pathlib.Path(__file__).resolve().parent;E,L=sys.argv[1:3]
panel=[]
def put(k,t,d=None,arg=1):panel.append((k,compile_doc(k,t,d,arg)))
# All formula cases inside whose static shape can propose a change; no observed baseline cap expected.
for row in PANEL if 'PANEL'in globals()else []:pass
for r in json.load(open(P/'R1-FORMULA-PANEL.json')):
 if r['case'].startswith('in'):
  panel.append(('formula-'+r['key'],r['old_doc']))
# B14: initializer analysis allowed behind let, removing let is refused.
A=choose(make('option',1,lit(2)),'option',((1,'x',local('x')),),lit(0))
put('B14-keep-let',add(let('x',A,local('x')),lit(1)))
# selection of removed actual argument site should prevent suggestion in linked-exact.
put('selection-removed',call('f',local('p')),{'f':fn(('p',),local('p'))})
d=panel[-1][1];a=d['program']['definitions']['main']['sites']['s0'][2][0];d['selection']=['main',a,1]
# old name collision, new writer must reserve caller parameter.
put('param-collision',call('f',local('p')),{'f':fn(('p',),add(local('p'),lit(1)))})
d=panel[-1][1];m=d['program']['definitions']['main'];m['parameters']=['dot384_1']
for x in m['sites'].values():
 if x==['local','main.p']:x[1]='main.dot384_1'
# path count: original one literal 65535, new replaces two occurrences of same parameter by duplicated rooted literal.
put('path-count',call('f',lit(1)),{'f':fn(('p',),dup('compare',local('p')))})
d=panel[-1][1];pool=d['pool'];leaf=next(k for k,v in pool.items()if v==1);p=leaf
for j in range(15):
 q='double'+str(j);pool[q]=['tuple',[p,p]];p=q
main=d['program']['definitions']['main'];s=main['sites']['s0'][2][0];main['sites'][s]=['literal',p]
# Unvisited let branch, no pretend static saving.
put('unvisited',choose(lit(NONE),'option',((1,'x',let('z',lit(1),local('z'))),),lit(2)))
put('short-original',let('x',lit(1),local('x')));panel[-1][1]['grant']['W']=1
put('scheduled',let('x',lit(1),local('x')));panel[-1][1]['context']['schedule']={'selection':['main','entry',1],'after':'hold','cause':'test'}
# Reproducible random restricted corpus, all source shapes valid and varied actual reached counts.
rng=random.Random(40584)
for i in range(80):
 k=i%5;x=rng.randrange(8);y=rng.randrange(8)
 if k==0:t=let('a',lit(x),local('a'));defs={}
 elif k==1:t=let('a',lit(x),tup(local('a'),local('a'),lit(y)));defs={}
 elif k==2:t=call('f',lit(x),lit(y));defs={'f':fn(('p','q'),add(local('p'),local('q')))}
 elif k==3:t=call('f',lit(x));defs={'f':fn(('p',),dup('add',local('p')))}
 else:t=choose(lit(cv('option',rng.randrange(2),1)),'option',((1,'b',let('a',lit(x),local('a'))),),lit(y));defs={}
 put('random-'+str(i),t,defs)
(P/'R1-TOOL-PANEL.json').write_text(json.dumps(panel,ensure_ascii=False,separators=(',',':'))+'\n')
(P/'R1-TOOL-PANEL.sha256').write_text(sha((P/'R1-TOOL-PANEL.json').read_bytes())+'  R1-TOOL-PANEL.json\n')
rows=[]
for k,d in panel:
 verified,audit=Q.verify(d,E,L)
 vs=[]
 for x in verified:
  q=x['suggestion'];data=wire(x['candidate']);assert sha(data)==q['input_sha256']
  # Independent same-input capture, not merely accepting gate's log; exact both observer status/result/price.
  checks=[run(x['candidate'],E,L,o)for o in ('ordinary','linked-exact')]
  ok=all(c['status']=='RETURN'and c['terminal']==a['terminal']and c['paid']==a['paid']and c['input_sha256']==q['input_sha256']and c['stdout_sha256']==a['stdout_sha256']for c,a in zip(checks,x['reference']))
  vs.append({'q':q,'checks':checks,'match':ok})
 rows.append({'key':k,'verified':vs,'audit':audit,'all_verified_exact':all(x['match']for x in vs)})
(P/'R1-TOOL-RESULTS.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n'for r in rows))
for r in rows:
 if r['key']in ('B14-keep-let','selection-removed','param-collision','path-count','unvisited','short-original','scheduled'):
  print(r['key'],'suggested',len(r['verified']),'withheld',r['audit']['status'],r['audit'].get('withheld'),flush=True)
print('tool',len(rows),'docs',sum(len(r['verified'])for r in rows),'verified suggestions',sum(x['match']for r in rows for x in r['verified']),'exact independent repeats',flush=True)
assert all(r['all_verified_exact']for r in rows)
for key in ('B14-keep-let','selection-removed','path-count','unvisited','short-original','scheduled'):assert not next(r for r in rows if r['key']==key)['verified'],key
# Exact no-output controls for CLI with missing reference, malformed JSON, and duplicate member.
with tempfile.TemporaryDirectory()as td:
 t=pathlib.Path(td);inp=t/'in.json';out=t/'out.json';inp.write_bytes(wire(panel[0][1]))
 cases=[]
 for label,b,args in [('no-evaluator',inp.read_bytes(),[]),('malformed',b'{"x":', ['--evaluator',E,'--lock',L]),('duplicated',b'{"program":{},"program":{}}',['--evaluator',E,'--lock',L])]:
  inp.write_bytes(b);r=subprocess.run([sys.executable,'-B',str(P/'suggest.py'),str(inp),'--emit',str(out),*args],capture_output=True,timeout=10)
  cases.append({'case':label,'exit':r.returncode,'stdout':r.stdout.decode(),'stderr':r.stderr.decode(),'file_exists':out.exists(),'match':r.returncode==2 and not out.exists()})
 (P/'R1-TOOL-CLI.json').write_text(json.dumps(cases,indent=1)+'\n')
 assert all(r['match']for r in cases)
