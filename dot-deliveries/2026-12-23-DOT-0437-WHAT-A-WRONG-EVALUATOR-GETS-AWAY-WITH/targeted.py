"""Discovery panel after original campaign, intentionally targeted; freeze before executing."""
import pathlib,json,base64,copy,hashlib,collections,sys
from run import P,read_docs,module,bounded,mutants,jline
def gen():
 base=json.loads(next(b for g,n,b,_ in read_docs()if n=='hold-entry'))
 base['context']['schedule']='no-external-interruption';base['grant']={'W':10000,'C':10000};base['selection']=['d','r',1]
 out=[]
 def add(name,edit):
  d=copy.deepcopy(base);d['start']=name;edit(d);b=json.dumps(d,ensure_ascii=False,separators=(',',':')).encode()+b'\n';out.append(dict(group='candidate',id=name,raw=base64.b64encode(b).decode(),sha256=hashlib.sha256(b).hexdigest()))
 def sites(d):return d['program']['definitions']['d']['sites']
 add('T-start-integer',lambda d:d.update(start=3))
 add('T-width-bool',lambda d:d['pool'].update(x=['natural',True,'1']))
 add('T-empty-width',lambda d:d['pool'].update(x=['natural',0,'']))
 add('T-ambiguous-root-case',lambda d:d.update(pool={'x':['case','a',3,0,'n'],'n':1},declarations=[['a',1],['a',2]]))
 def ruled(d,extra):
  d.update(declarations=[['a',1]],pool={'x':['case','a',1,0,'n'],'n':1})
  d['program']['definitions']['d']['sites']={'a':['local','d.p'],'r':['call','f',['a']]}
  d['program']['definitions']['f']={'parameters':['p'],'rules':[{'patterns':[['con','a',0,[['var','u']]]]+[],'body':'r'}],'sites':{'r':['local','f.r0.u']}}
  d['program']['definitions']['f']['rules'][0]['patterns'][0].append(extra)
 add('T-extra-pattern',lambda d:ruled(d,0))
 def call(d):
  sites(d).update(a=['local','d.p'],r=['call','f',['a'],0]);d['program']['definitions']['f']={'parameters':['p'],'root':'r','sites':{'r':['local','f.p']}}
 add('T-extra-call',call)
 def analysis(d,else_):
  sites(d).update(a=['local','d.p'],b=['local','d.p'],r=['case_of','a','missing',[[0,'b']],'c'if else_ else None])
  if else_:sites(d)['c']=['local','d.p']
 add('T-undeclared-choice-else',lambda d:analysis(d,True));add('T-undeclared-choice-noelse',lambda d:analysis(d,False))
 add('T-extra-prim',lambda d:sites(d).update(a=['local','d.p'],b=['local','d.p'],r=['prim','add',['a','b'],0]))
 add('T-wrong-pool-type',lambda d:d['pool'].update(x=['case','a',2,0,'n',0],n=1))
 with (P/'TARGETED.jsonl').open('w')as f:
  for d in out:f.write(jline(d))
 print(len(out))
def test():
 rows=json.loads((P/'DISPOSITIONS.json').read_text());want=[x for x in rows if x['base_kills']==0];docs=list(map(json.loads,(P/'TARGETED.jsonl').open()))
 assert len(want)==30
 m=module(compile(mutants.SRC,'model-mutant','exec'));base=[]
 for d in docs:
  raw=base64.b64decode(d['raw'])
  for o in('ordinary','linked-exact'):
   r,ls,_=bounded(m,raw,o,True);base.append((d,o,raw,r,ls))
 with (P/'TARGETED-BASELINE.jsonl').open('w')as f:
  for d,o,b,r,ls in base:f.write(jline(dict(group='candidate',id=d['id'],observer=o,result=r,sha256=d['sha256'],lines=sorted(ls))))
 out=[]
 for x in want:
  m=module(mutants.mutation(int(x['id'][1:])))
  for d,o,b,r,ls in base:
   rr,_,_=bounded(m,b,o);out.append(dict(mutant=x['id'],group='candidate',id=d['id'],observer=o,result=rr,baseline=r,killed=type(r[0])is int and rr[0]not in('TIME','SIZE')and rr!=r))
 with (P/'TARGETED-RESULTS.jsonl').open('w')as f:
  for r in out:f.write(jline(r))
 print('targeted kills',sorted({x['mutant']for x in out if x['killed']}))
if __name__=='__main__':globals()[sys.argv[1]]()
