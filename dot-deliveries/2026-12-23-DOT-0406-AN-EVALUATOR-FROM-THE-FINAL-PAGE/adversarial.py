"""Frozen additional document controls; predicted before native comparison."""
import blind,copy,json,pathlib,subprocess,hashlib
P=pathlib.Path(__file__).resolve().parent
base={'batch':'A406','start':'base','context':{'admission':'A','admission_map':'M','build':'B','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':'P','schedule':'no-external-interruption','scope':'serial-root'},'admissions':{'h':'n'},'pool':{'n':1},'builtin_pool':[],'offered':['h'],'declarations':[],'grant':{'W':4,'C':4},'program':{'entry':'d','definitions':{'d':{'parameters':['p'],'root':'r','sites':{'r':['local','d.p']}}}},'selection':['d','r',1]}
cases=[]
def add(name,mut):
 d=copy.deepcopy(base);d['start']=name;mut(d);cases.append(d)
def sites(d):return d['program']['definitions']['d']['sites']
add('extra-local-field',lambda d:sites(d)['r'].append('junk'))
add('extra-tuple-field',lambda d:sites(d).update(r=['tuple',[],0]))
add('extra-primitive-field',lambda d:sites(d).update(r=['prim','add',['x','x'],0],x=['local','d.p']))
add('nonstring-batch',lambda d:d.update(batch=4))
add('nonstring-context',lambda d:d['context'].update(build=8))
add('nonstring-interrupt-cause',lambda d:d['context'].update(schedule={'selection':['d','r',1],'after':'commit','cause':4}))
add('dangling-reserved',lambda d:d.update(builtin_pool=['unknown']))
add('empty-parameter',lambda d:d['program']['definitions']['d'].update(parameters=['']))
add('unknown-top-member',lambda d:d.update(extra=1))
add('duplicate-content',lambda d:d['pool'].update(m=1))
add('missing-grant',lambda d:d.pop('grant'))
add('empty-selection',lambda d:d.update(selection=[]))
add('invalid-local',lambda d:sites(d).update(r=['local','d.q']))
add('extra-case-field',lambda d:(d.update(declarations=[['a',1]]),sites(d).update(r=['case','a',0,'x',0],x=['local','d.p'])))
add('extra-length-field',lambda d:sites(d).update(r=['length','x',0],x=['local','d.p']))
add('bad-binary',lambda d:d['pool'].update(n=['natural',2,'10']))
add('bad-legacy-label',lambda d:d['context']['descriptors'].update(profile='a2-pair',canonical='K1'))
def blob(d):return json.dumps(d,ensure_ascii=False,separators=(',',':')).encode()
def digest(b):return hashlib.sha256(b).hexdigest()
def freeze():
 with open(P/'ADVERSARIAL-EXPECTED.jsonl','w') as f:
  for d in cases:
   for o in ['ordinary','linked-exact']:
    raw=blob(d);rc,b=blind.evaluate(raw,o);f.write(json.dumps(dict(document=d,observer=o,rc=rc,hash=digest(b)))+'\n')
def run():
 with open(P/'ADVERSARIAL-ACTUAL.jsonl','w') as f:
  for row in map(json.loads,open(P/'ADVERSARIAL-EXPECTED.jsonl')):
   d=row['document'];o=row['observer'];raw=blob(d);r=subprocess.run([str(P.parent/'build/evaluator'),str(d['batch'])+'/'+d['start'],o,'program-stdin',str(len(raw))],input=raw,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=5)
   f.write(json.dumps(dict(row,actual_rc=r.returncode,actual_hash=digest(r.stdout),stderr=r.stderr.decode(),match=(row['rc'],row['hash'])==(r.returncode,digest(r.stdout))))+'\n')
if __name__=='__main__':import sys;globals()[sys.argv[1]]()
