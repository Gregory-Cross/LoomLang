"""Join fresh scanner rows to the replay ledger and account for the full residual set."""
import argparse
from collections import Counter
import json
from pathlib import Path

DIVIDER=b'(* ---- the run '
EXPECTED={
 'regular': {'nat.ml':[35,36,49,63,90,107,169], 'admission.ml':[322,346],
             'program.ml':[443,822,3788]},
 'probe': {'nat.ml':[35,36,49,63,90,107,169], 'admission.ml':[390,420],
           'program.ml':[535,921,1213,2583,4087]},
}
def flags(p):
    out=[]
    for fields in (line.split('\t') for line in p.read_text().splitlines() if line.startswith('P\t')):
        _,file,a,b,line,col,kind,ghost,*args=fields
        masks=[int(arg.split(',')[2]) for arg in args]
        cutoff=31 if any(mask&4 for mask in masks) else 15
        if sum(bool(mask&cutoff) for mask in masks)>1:
            out.append((file,int(a),int(b),int(line),int(col),kind,ghost,args))
    return out

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('fresh',type=Path)
    a=p.parse_args().fresh
    led=json.loads((a/'replay/offsets.json').read_bytes())
    before=(a/'rewrite/root/src/program.ml').read_bytes()
    after=(a/'check/root/src/program.ml').read_bytes()
    assert before[:before.index(DIVIDER)]==after[:after.index(DIVIDER)]
    groups=led['plans']+led['retained']
    assert len(groups)==len({(r['start'],r['end'],r['kind']) for r in groups})==142
    assert all(before.index(DIVIDER)<=r['start']<r['end']<=len(before) for r in groups)
    for r in groups:
        assert any(pr in r['profiles'] for pr in EXPECTED)
        assert all(r['start']<=u<v<=r['end'] for u,v in r['args'])
    result={}
    for pr,expected in EXPECTED.items():
        wd=[a/m for m in ('rewrite','check')]
        typed=[(w/'typed'/pr/'program.ml').read_bytes() for w in wd]
        cut=[s.index(DIVIDER) for s in typed]
        assert cut[0]==cut[1] and typed[0][:cut[0]]==typed[1][:cut[1]]
        old,new=[flags(w/'scans'/f'{pr}.tsv') for w in wd]
        in_run=lambda r,c:r[0]=='program.ml' and r[1]>=c
        assert [r for r in old if not in_run(r,cut[0])]==[r for r in new if not in_run(r,cut[1])]
        source_hits=Counter((r[1],r[3],r[4]) for r in old if in_run(r,cut[0]))
        ledger_hits=Counter(tuple(x) for r in groups for x in r['profiles'].get(pr,[]))
        assert source_hits==ledger_hits
        run_after=[r for r in new if in_run(r,cut[1])]
        assert len(run_after)==1
        survivor=run_after[0]
        assert survivor[5]=='cons' and b'digits_of left' in typed[1][survivor[1]:survivor[2]] and b'digits_of right' in typed[1][survivor[1]:survivor[2]]
        assert {f:[r[3] for r in new if r[0]==f] for f in {r[0] for r in new}}==expected
        result[pr]={'old_runtime_flags':sum(source_hits.values()),'new_runtime_flags':len(run_after),
                    'outside_runtime_flag_rows_unchanged':len(new)-len(run_after),
                    'retained':{'file':survivor[0],'staged_line':survivor[3],'staged_column':survivor[4],'kind':survivor[5]},
                    'all_remaining':expected}
    print(json.dumps({'preimage_divider_line':before[:before.index(DIVIDER)].count(b'\n')+1,
                      'runtime_groups':len(groups),'lifts':len(led['plans']),'profiles':result},indent=2))
if __name__=='__main__':
    main()
