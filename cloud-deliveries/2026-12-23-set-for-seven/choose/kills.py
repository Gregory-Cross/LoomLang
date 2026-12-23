"""every kill that is known, as fault -> [signature of the start]; a signature leaves out batch and start, which only label"""
import json,sys,os,hashlib; S=sys.argv[1]
from collections import defaultdict
sig=lambda j:hashlib.sha256(json.dumps([j[k] for k in sorted(j) if k not in('batch','start')],sort_keys=True).encode()).hexdigest()
eq={x['id'] for x in json.load(open(S+'/faults-ocaml/mutants.json')) if x.get('equivalent')}
SRC=[('ml',S+'/try/starts.jsonl',S+'/w/first.json'),('ml',S+'/w/second.jsonl',S+'/w/second.json'),('ml',S+'/w/third.jsonl',S+'/w/third.json'),('ml',S+'/faults-ocaml/extra.jsonl',S+'/faults-ocaml/extra-kills.json'),
 ('c',S+'/try/starts.jsonl',S+'/w/cfirst.json'),('c',S+'/faults-c/pool.jsonl',S+'/faults-c/pool-kills.json'),('c',S+'/faults-c/extra.jsonl',S+'/faults-c/extra-kills.json')]
def load():
    K=defaultdict(set); seen={'ml':set(),'c':set()}
    for tag,st,f in SRC:
        if not os.path.exists(f): continue
        m={}
        for l in open(st): j=json.loads(l); m[j['batch']+'/'+j['start']]=sig(j); seen[tag].add(m[j['batch']+'/'+j['start']])
        d=json.load(open(f)); d=d.get('mutants',d)
        for i,x in d.items():
            if i in eq or not isinstance(x,dict) or 'kills' not in x: continue
            K[tag+':'+i].update(m[k] for k in x['kills'] if k in m)
    return K,seen
if __name__=='__main__':
    K,seen=load(); json.dump({k:sorted(v) for k,v in K.items()},open(S+'/w/kills.json','w')); print(len(K),{t:len(v) for t,v in seen.items()},'no kill known',[k for k,v in K.items() if not v])
