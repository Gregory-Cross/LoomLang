#!/usr/bin/env python3
"""Convert a user claim to an E4 ordinary start. Only conversion, not validation."""
import json,sys,pathlib
HERE=pathlib.Path(__file__).resolve().parent
def start(d,W=100000000,C=100000000,name="matching"):
    p=json.loads((HERE/'program.json').read_text());pool=dict(p['pool']);memo={('nat',n):k for k,n in pool.items()}
    def intern(v):
        if type(v) is int and v>=0:key=('nat',v);form=v
        elif type(v) is list:
            ids=tuple(intern(x) for x in v);key=('tuple',ids);form=['tuple',list(ids)]
        else:raise ValueError("Loom values here are nonnegative integers and arrays")
        if key not in memo:
            label=f'v{len(pool)}';memo[key]=label;pool[label]=form
        return memo[key]
    label=intern([d[k] for k in ['left','right','edges','matching','left_cover','right_cover']])
    return {**p,'pool':pool,'batch':'matching','start':name,'context':{'admission':'A0','admission_map':'M0','build':'B0',
      'descriptors':{'canonical':'K0','hash':'H0','profile':'a4-pair'},'export':'b','program':'P0','schedule':'no-external-interruption','scope':'serial-root'},
      'admissions':{'input':label},'offered':['input'],'grant':{'W':W,'C':C},'selection':['main','s0',1]}
if __name__=='__main__':
    if len(sys.argv) not in (3,5):raise SystemExit("usage: start.py claim.json start.json [W C]")
    d=json.loads(pathlib.Path(sys.argv[1]).read_text());w,c=map(int,sys.argv[3:]) if len(sys.argv)==5 else (100000000,100000000)
    pathlib.Path(sys.argv[2]).write_text(json.dumps(start(d,w,c,pathlib.Path(sys.argv[1]).stem),indent=2)+'\n')
