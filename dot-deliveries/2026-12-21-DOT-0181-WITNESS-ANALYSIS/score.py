"""Replay one rule fault at a time against fixed prediction starts and a frozen finite panel."""
from collections import Counter
from hashlib import sha256
import csv
import json
from pathlib import Path
from time import monotonic

from fault_catalogue import inventory
from model import Desk,write
from propose import ordered_grid

HERE = Path('.')
R = HERE/'../inputs/reference/ocaml'
OBS = ('ordinary','linked-exact')
OUT_OF_SCOPE = ('not-run','capped','outside-trial')
MAX_TRIALS = 600_000

def byte_hash(p):
    return sha256(p.read_bytes()).hexdigest()

def load(p):
    return json.loads(p.read_text(encoding='utf-8'))

def run(d, fault=''):
    return [Desk(d,o,fault).run() for o in OBS]

def key(d):
    return d['batch']+'/'+d['start']

def grade_public(r):
    if r.get('projection') is not None:
        return r['projection']
    # A raw transport diagnostic remains unverified; compare coarse
    # modeled disposition/ground, not stderr wording or a record file.
    if r['status'] in ('pre-entry','tool-error'):
        return {'disposition':r['status'],'grounds':r['grounds']}
    return {'disposition':r['status']}

def private_signature(r):
    ks=('outcome','events','structures','order','settled','commits',
        'activation_count','max_modeled_frames','selected','paid_kinds')
    return {k:r[k] for k in ks if k in r}

def compact(r):
    z={'projection_or_disposition':grade_public(r)}
    for k in ('settled','commits','selected','activation_count','max_modeled_frames','notes'):
        if k in r:z[k]=r[k]
    if r.get('outcome',{}).get('kind')!='return' and 'outcome' in r:
        z['outcome']=r['outcome']
    return z

def first_delta(a,b):
    for k in ('events','structures','order','outcome','max_modeled_frames','activation_count','settled'):
        x=a.get(k);y=b.get(k)
        if x==y:continue
        if not isinstance(x,list) or not isinstance(y,list):
            return {'field':k,'baseline':x,'mutant':y}
        for i in range(max(len(x),len(y))):
            xx=x[i] if i<len(x) else None
            yy=y[i] if i<len(y) else None
            if xx!=yy:return {'field':k,'offset':i,'baseline':xx,'mutant':yy}
    return None

def change(d,a,b):
    if a[0]['status'] in OUT_OF_SCOPE or a[1]['status'] in OUT_OF_SCOPE:return None
    ao,ax=map(grade_public,a)
    bo,bx=map(grade_public,b)
    if ao!=bo:
        level='ordinary-or-pre-entry'
        i=0
    elif ax!=bx:
        level='linked-exact-only'
        i=1
    elif any(private_signature(o)!=private_signature(q) for o,q in zip(a,b)):
        level='private-only'
        i=0 if private_signature(a[0])!=private_signature(b[0]) else 1
    else:
        return None
    return dict(id=key(d),level=level,observer=OBS[i],grant=d['grant'],selection=d['selection'],
                baseline=compact(a[i]),mutant=compact(b[i]),delta=first_delta(a[i],b[i]),
                contextual=any(r.get('notes') for r in a+b))

def get_size(d):
    return sum(len(x['sites']) for x in d['program']['definitions'].values())

def prescore():
    inputs=[R/'b6-program-starts.json',R/'b8-program-starts.json']
    bounds=[Path(x) for x in ('model_v1.py','model.py','b6_reconcile.py','propose.py','fault_catalogue.py','score.py','FREEZE-V1.sha256','PROPOSED-INDEX.json')]
    documents=sorted(Path('proposed').glob('*.json'))
    freeze={'files':{str(x):byte_hash(x) for x in bounds+inputs+documents},
            'limits':{'max_modeled_sites_per_run':512,'max_modeled_frames':64,
                      'comparison_grid_operands':[0,7],'comparison_grid_optional_C':[0,3],
                      'max_total_purchases':MAX_TRIALS},
            'scatter':{'fixed_order':'B6 sheet then B8 sheet',
                       'minimum_order':'written sites, W+C, C, W, start name',
                       'public_rank':'predicted ordinary or disposition; then linked-exact; typed private evidence',
                       'scope':'B6 source-derived or B8 predicted; out-of-scope Divmod continuation excluded',
                       'before':'mutation scoring, not before B6 source reveal; original model and predictions were frozen separately'}}
    write('MUTATION-FREEZE.json',freeze)
    return freeze

def check_bound():
    bundle=load(Path('MUTATION-FREEZE.json'))
    for n,h in bundle['files'].items():
        if byte_hash(Path(n))!=h:raise ValueError('freeze changed: '+n)
    return bundle

def main():
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument('--freeze',action='store_true')
    args=ap.parse_args()
    if args.freeze:
        prescore();print('froze mutations, sources, and prospective dossiers before any mutant execution');return
    check_bound();started=monotonic()
    fixed=load(R/'b6-program-starts.json')+load(R/'b8-program-starts.json')
    docs=[load(p) for p in sorted(Path('proposed').glob('*.json'))]
    indices={x['id']:x for x in load(Path('PROPOSED-INDEX.json'))}
    prospective=docs+list(ordered_grid())
    def sortd(d):
        p=d['grant'];return get_size(d),p['W']+p['C'],p['C'],p['W'],d['start']
    prospective.sort(key=sortd)
    fixeda=[(d,run(d)) for d in fixed]
    assert len({key(d) for d in fixed+prospective})==len(fixed+prospective)
    newa=[(d,run(d)) for d in prospective]
    mids=inventory()
    maxobs=2*(1+len(mids))*(len(fixed)+len(prospective))
    assert maxobs <= MAX_TRIALS, 'CAPPED: total purchases before scoring exceeded'
    count=2*(len(fixed)+len(prospective))
    results=[]
    matrix={}
    newminimum=set()
    controls={}
    faults_for_docs={key(d):[] for d in docs}
    for mut in mids:
        m=mut['id']
        fixed_h=Counter()
        fixed_first={}
        fh_each={}
        first_pred_chronological=None
        for d,z in fixeda:
            if z[0]['status'] in OUT_OF_SCOPE or z[1]['status'] in OUT_OF_SCOPE:continue
            a=run(d,m);count+=2
            differences=change(d,z,a)
            if differences:
                j=differences['level']
                fixed_h[j]+=1
                fixed_first.setdefault(j,differences)
                dat=fh_each.setdefault(d['batch'],{})
                dat.setdefault(j,differences)
                if first_pred_chronological is None:first_pred_chronological=differences
        first_new={}
        # Search the entire bounded grid once per fault; no satisficing min.
        new_h=Counter()
        for d,z in newa:
            a=run(d,m);count+=2
            differences=change(d,z,a)
            if differences:
                j=differences['level']
                new_h[j]+=1
                first_new.setdefault(j,differences)
                if not (fixed_h['ordinary-or-pre-entry'] or fixed_h['linked-exact-only']) and key(d) in faults_for_docs:
                    faults_for_docs[key(d)].append([m,j])
        priority=['ordinary-or-pre-entry','linked-exact-only','private-only']
        primary=next((fixed_first[v] for v in priority if v in fixed_first),None)
        augmentation=next((first_new[v] for v in priority if v in first_new),None)
        if first_pred_chronological is not None:
            controls[m]=first_pred_chronological
        if augmentation and (not fixed_h or primary['level']=='private-only'):
            newminimum.add(augmentation['id'])
        if primary is None:
            final='not-separated'
        else:
            final=primary['level']
        matrix[m]=dict(row=mut,first_fixed_in_sheet_order=first_pred_chronological,first_per_observer=fixed_first,
                       first_by_batch=fh_each,fixed_hits=dict(fixed_h),status=final,
                       first_proposed_per_observer=first_new,prospective_hits=dict(new_h))
        results.append([m,mut['group'],mut['rule'],mut['change'],
                        *(fixed_first[x]['id'] if x in fixed_first else '' for x in priority),
                        final,augmentation['id'] if augmentation else '',augmentation['level'] if augmentation else '',
                        len([j for j in fixed_h.values() if j]),sum(fixed_h.values()),sum(new_h.values())])
    assert count<=MAX_TRIALS
    with Path('MUTATION-MATRIX.tsv').open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f,delimiter='\t',lineterminator='\n')
        w.writerow(['id','group','rule','mutation','first_fixed_ordinary','first_fixed_exact_only',
                    'first_fixed_private_only','fixed_status','strongest_new_observer_minimum',
                    'new_observer','distinct_fixed_channels','fixed_notices','new_notices'])
        w.writerows(results)
    write('MUTATION-EVIDENCE.json',matrix)
    snapshot=[]
    for d,z in newa:
        if key(d) in faults_for_docs:
            snapshot.append({'id':key(d),'grant':d['grant'],'tested_shape':indices[d['start']]['description'],
                             'sites':get_size(d),'predictions':{o:compact(r) for o,r in zip(OBS,z)},
                             'paid_events':[dict(kind=e['kind'],site=e['key'],debit=e['debit'])
                                             for e in z[0].get('events',[]) if e['terminal']=='commit'],
                             'notices_fixed_public_survivors':faults_for_docs[key(d)]})
    write('PROPOSED-RESULTS.json',snapshot)
    pth=Path('minimal');pth.mkdir(exist_ok=True)
    for d,z in newa:
        if key(d) in newminimum and key(d) not in faults_for_docs:
            write(pth/(d['start']+'.json'),dict(start=d,predictions={x:compact(r) for x,r in zip(OBS,z)}))
    unfound=[]
    for m,e in matrix.items():
        if not any(x in e['first_per_observer'] for x in priority[:2]):
            unfound.append(dict(fault=m,fixed=e['status'],first_new=e['first_proposed_per_observer']))
    scoped=[(d,q) for d,q in fixeda if q[0]['status'] not in OUT_OF_SCOPE and q[1]['status'] not in OUT_OF_SCOPE]
    stat=dict(fixed_specimens=len(fixed),fixed_comparable=len(scoped),proposed_documents=len(docs),
              bounded_grid_count=len(prospective)-len(docs),modeled_purchases=count,mutants=len(mids),
              fixed_counts=dict(Counter(x['status'] for x in matrix.values())),
              b6_counts=dict(Counter(q[0]['status'] for d,q in fixeda if d['batch']=='B6')),
              b8_counts=dict(Counter(q[0]['status'] for d,q in fixeda if d['batch']=='B8')),
              fixed_public_survivors=len(unfound),
              public_survivors=unfound,clock_seconds=round(monotonic()-started,3))
    write('MUTATION-COUNTS.json',stat)
    print({k:v for k,v in stat.items() if k!='public_survivors'})
    check_bound()
if __name__=='__main__':main()
