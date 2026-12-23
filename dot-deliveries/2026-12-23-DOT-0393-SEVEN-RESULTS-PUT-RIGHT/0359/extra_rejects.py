"""Added after review: inputs that must be refused, one or more per check of PROGRAM.json that the 310-start panel does not miss when lost.
python -B extra_rejects.py          full model: refuse all; with the named check replaced by the literal true, accept
Native: use bound outer graph-panels.py with shared lock and explicit caps.
"""
from checker import *
from fixtures import unpack,independent
import copy,subprocess
P=Path(__file__).resolve().parent
def without(name,site,arm):
    prog=copy.deepcopy(PROGRAM);nodes=prog['definitions'][name]['sites'];nodes[nodes[site][1]]=['literal','true' if arm=='yes' else 'false']
    return prog
def main(exe=None):
    if exe is not None: raise SystemExit("Use bounded graph-panels.py for native checks, not this convenience script")
    rows=json.loads((P/'EXTRA-REJECTS.json').read_text());lost=0
    for r in rows:
        x=unpack(r['input']);d=document(x,r['key'],{'W':10**7,'C':10**7});m=PaperModel(d)
        assert independent(x)==r['expected']=='refused'==conclusion(m.run()),r['key']
        for c in r['lost_checks']:
            name,site,arm=c.split(':')[0].split('/');q=dict(d,program=without(name,site,arm))
            assert conclusion(PaperModel(q).run())!='refused',(r['key'],c);lost+=1
        if exe:
            d['grant']={'W':m.w,'C':m.c};raw=(json.dumps(d,ensure_ascii=False,separators=(',',':'),sort_keys=True)+'\n').encode()
            e=subprocess.run([exe,d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(raw))],input=raw,capture_output=True,timeout=60)
            z=[json.loads(l) for l in e.stdout.splitlines() if b'"public-projection"' in l]
            assert e.returncode==0 and len(z)==1 and 'result' in z[0]['projection'] and 'planar' not in str(z[0]['projection']['result']),(r['key'],e.returncode)
    print('refused',len(rows),'false claims',sum(r['claim_is_false'] for r in rows),'lost checks noticed',lost,'evaluator' if exe else 'model only')
if __name__=='__main__':main(*sys.argv[1:])
