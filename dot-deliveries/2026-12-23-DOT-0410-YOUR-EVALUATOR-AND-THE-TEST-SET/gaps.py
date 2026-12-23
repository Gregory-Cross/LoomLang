import pathlib,sys,json,hashlib,copy,subprocess
P=pathlib.Path(__file__).resolve().parent;M=next((P.parent/'inputs/dot-deliveries').glob('*0406*'));sys.path.insert(0,str(M))
import blind
base=dict(batch='D0410',start='',context=dict(admission='A',admission_map='M',build='B',descriptors=dict(canonical='K0',hash='H0',profile='a3a-pair'),export='b',program='P',schedule='no-external-interruption',scope='serial-root'),admissions={'h':'x'},pool={'x':2},builtin_pool=[],declarations=[],offered=['h'],grant={'W':0,'C':0},program={'entry':'d','definitions':{'d':{'parameters':['p'],'root':'r','sites':{}}}},selection=['d','r',1])
def sha(b):return hashlib.sha256(b).hexdigest()
def make():
 for name,sites,w,pool in [
  ('compare-workcheck-wrong-kind',{'r':['prim','compare',['a','b']],'a':['local','d.p'],'b':['literal','e']},6,{'e':['tuple',[]]}),
  ('length-workcheck-wrong-kind',{'r':['length','a'],'a':['local','d.p']},2,{}),
  ('sub-constructioncheck',{'r':['prim','sub',['a','b']],'a':['local','d.p'],'b':['literal','y']},30,{'y':1})]:
  d=copy.deepcopy(base);d['start']=name;d['pool'].update(pool);d['program']['definitions']['d']['sites']=sites;d['grant']['W']=w;yield d
def freeze():
 for d in make():
  raw=(json.dumps(d,separators=(',',':'),ensure_ascii=False)+'\n').encode();(P/(d['start']+'.json')).write_bytes(raw)
  for o in ('ordinary','linked-exact'):
   rc,b=blind.evaluate(raw,o);assert rc==0;(P/(d['start']+'-'+o+'.jsonl')).write_bytes(b)
def check():
 exe=P.parent.parent/'q0406/build/evaluator'
 assert sha(exe.read_bytes())==(M/'NATIVE.sha256').read_text().split()[0]
 for d in make():
  raw=(P/(d['start']+'.json')).read_bytes()
  for o in ('ordinary','linked-exact'):
   w=(P/(d['start']+'-'+o+'.jsonl')).read_bytes()
   r=subprocess.run([str(exe),d['batch']+'/'+d['start'],o,'program-stdin',str(len(raw))],input=raw,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=5)
   print(d['start'],o,r.returncode,len(r.stdout),sha(r.stdout),r.returncode==0 and r.stdout==w)
if __name__=='__main__':globals()[sys.argv[1]]()
