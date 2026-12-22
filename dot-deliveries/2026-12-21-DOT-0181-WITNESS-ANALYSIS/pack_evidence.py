"""Deduplicate related first-notice records without changing any scored cell."""
import argparse
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path

def canonical(obj):
    return json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(',',':'))

def main():
    a=argparse.ArgumentParser()
    a.add_argument('raw',type=Path);a.add_argument('destination',type=Path)
    opts=a.parse_args()
    raw=opts.raw.read_bytes()
    matrices=json.loads(raw)
    groups=defaultdict(dict)
    for m in matrices.values():
        old=m.copy()
        slot={}
        notices=[]
        def ref(x):
            if x is None:return None
            k=canonical(x)
            if k not in slot:
                slot[k]=len(notices);notices.append(x)
            return slot[k]
        m['first_fixed_in_sheet_order']=ref(m['first_fixed_in_sheet_order'])
        for tag in ('first_per_observer','first_proposed_per_observer'):
            m[tag]={k:ref(v) for k,v in m[tag].items()}
        m['first_by_batch']={b:{k:ref(v) for k,v in f.items()}
                             for b,f in m['first_by_batch'].items()}
        m['notices']=notices
        # Check reversibility before replacing the large scalar representation.
        check=m.copy()
        check.pop('notices')
        v=m['first_fixed_in_sheet_order']
        check['first_fixed_in_sheet_order']=None if v is None else notices[v]
        for tag in ('first_per_observer','first_proposed_per_observer'):
            check[tag]={k:notices[v] for k,v in m[tag].items()}
        check['first_by_batch']={b:{k:notices[v] for k,v in f.items()}
                                 for b,f in m['first_by_batch'].items()}
        assert check==old
        groups[m['row']['group']][m['row']['id']]=m
    opts.destination.mkdir(exist_ok=True)
    members=[]
    for name, group in sorted(groups.items()):
        p=opts.destination/(name+'.json')
        # One mutant per physical line, stable sorting within that line.
        x='{\n'+',\n'.join('  '+canonical(k)+': '+canonical(v) for k,v in group.items())+'\n}\n'
        p.write_text(x,encoding='utf-8')
        members.append({'file':p.name,'bytes':p.stat().st_size,'sha256':sha256(p.read_bytes()).hexdigest(),'mutants':len(group)})
    result={'source_raw_sha256':sha256(raw).hexdigest(),
            'schema':'first_* indexes in each mutant row are zero-based into its notices array; null is no notice',
            'files':members}
    (opts.destination/'INDEX.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(f'{len(matrices)} full rows roundtrip-verified, {len(members)} groups; max bytes {max(r["bytes"] for r in members)}')
if __name__=='__main__':main()
