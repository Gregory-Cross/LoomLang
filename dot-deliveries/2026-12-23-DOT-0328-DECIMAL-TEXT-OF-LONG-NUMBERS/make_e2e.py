from pathlib import Path
import json,hashlib
p=Path(__file__).resolve().parent
out=p/'e2e-inputs';out.mkdir(exist_ok=True)
rows=[]
for w in (512,4096,32768,131072,1000000):
 for op in ('add','shl'):
  profile='a3b-pair' if op=='add' else 'a4-pair'
  x=('1'*w) if op=='add' else '1'
  y='1' if op=='add' else format(w-1,'b')[::-1]
  d={'batch':'Dot0328','start':f'{op}-{w}','context':{'admission':'A0','admission_map':f'M{w}','build':'B0','descriptors':{'canonical':'K0','hash':'H0','profile':profile},'export':'b','program':f'P{w}','schedule':'no-external-interruption','scope':'serial-root'},'builtin_pool':['e','none'],'declarations':[],'pool':{'e':['tuple',[]],'none':['case','option',2,0,'e'],'x':['natural',len(x),x],'y':['natural',len(y),y]},'admissions':{'h0':'x'},'offered':['h0'],'grant':{'W':10*w+1024,'C':w+1},'program':{'entry':'d','definitions':{'d':{'parameters':['p'],'root':'n0','sites':{'n0':['prim',op,['n1','n2']],'n1':['local','d.p'],'n2':['literal','y']}}}},'selection':['d','n0',1]}
  raw=json.dumps(d,separators=(',',':')).encode()
  f=out/f'{op}-{w}.json';f.write_bytes(raw)
  rows.append({'op':op,'width':w,'file':f.name,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()})
(p/'../delivery/E2E_INPUTS.json').write_text(json.dumps(rows,indent=2)+'\n')
