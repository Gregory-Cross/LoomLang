"""Compare frozen projections and overlapping private witness fields.

Records are qualified one field at a time against the actual retained
observation. A difference that only the desk model cannot bind is not awarded
a frozen detector. An unchanged record for one mutant is not universal proof.
"""
from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import sys
from blind_panel import files,ingest,summary
from reconcile import records,anchor_model,norm,jline,compare_slice,model_public
from mutants import rows,PAIRS,module
import evaluator_v1

def m_event(r):
    de=r.get('detail',{})
    z={k:r[k] for k in ('op','pre','post','debit','prefix','phases','q','axis','deficits',
                       'result','interned','route','slots','width_enclosure',
                       'bound_positions','computed_natural') if k in r}
    z['e']=anchor_model(r['e'])
    z['activation']=r['e'][3]
    if 'phases' in r:
        z['size_reached']='SizePass' in r['phases']
        z['release']='Release' in r['phases']
    if 'operands' in r:
        z['operand_origins']=[[a,anchor_model(b) if b is not None else None] for a,b in r['operands']]
    if r['op'] in ('get','length') and 'axis' not in r and 'result' in r:
        z['accesses']=r.get('accesses',())
    for k in ('headers','source','contributions'):
        if k in de:
            z[k]=de[k]
    if 'assigned' in de:
        z['assigned']=[anchor_model(e) for e in de['assigned']]
    return norm(z)

def m_frozen_slice(out):
    m=norm(summary(out))
    if 'events' in out:
        m['events']=[m_event(r) for r in out['events']]
    return m

def different_public(m,b):
    return m['class']!=b['class'] or model_public(m)!=model_public(b)

def compact(x):
    s=jline(x)
    if len(s)>220:
        return s[:210]+'…'
    return x

def qualified_private(m,b,o):
    if b['class']!='run' or m['class']!='run' or o['class']!='run':
        return None
    for k in ('paid','available','first_stop'):
        b0,m0,o0=b.get(k),m.get(k),o.get(k)
        if k=='first_stop':
            b0=anchor_model(b0) if b0 is not None else None
            m0=anchor_model(m0) if m0 is not None else None
        if b0==o0 and b0!=m0:
            return {'field':k,'old':compact(b0),'new':compact(m0)}
    bb,mb,oo=b['events'],m['events'],o['events']
    # Structural fakes become a different event sequence, not a validation refusal.
    bv,mv,ov=([r.get('e') for r in q] for q in (bb,mb,oo))
    if bv==ov and bv!=mv:
        for n in range(max(len(bv),len(mv))):
            a,b2=(x[n] if n<len(x) else None for x in (bv,mv))
            if a!=b2:
                return {'field':'ordered reached event','index':n+1,'old':a,'new':b2}
    # If an unrelated event mismatch exists, don't use it as evidence, but
    # continue with the exact anchors and fields that independently agree.
    def key(r):
        return (*r.get('e',()),r.get('activation'),r.get('op'))
    mut={key(x):x for x in mb}
    ref={key(x):x for x in oo}
    for a in bb:
        tag=key(a)
        if tag not in ref or tag not in mut:
            continue
        y,z=mut[tag],ref[tag]
        for f in ('q','phases','result','interned','slots','accesses','route','bound_positions',
                  'assigned','operand_origins','width_enclosure','deficits','headers','contributions',
                  'pre','post','debit','prefix','activation','computed_natural','source'):
            if f in a and f in z and a[f]==z[f] and a[f]!=y.get(f):
                return {'field':f,'at':a['e'],'old':compact(a[f]),'new':compact(y.get(f))}
    return None

def desk_private(m,b):
    if b['class']!='run' or m['class']!='run':
        return None
    bv,mv=([r.get('e') for r in q] for q in (b['events'],m['events']))
    if bv!=mv:
        for n in range(max(len(bv),len(mv))):
            a,z=(v[n] if n<len(v) else None for v in (bv,mv))
            if a!=z:
                return {'field':'ordered reached event','index':n+1,'old':a,'new':z}
    for a,z in zip(b['events'],m['events'],strict=True):
        for f in ('q','phases','result','interned','slots','accesses','route','bound_positions',
                  'assigned','operand_origins','width_enclosure','deficits','headers','contributions',
                  'pre','post','debit','prefix','activation','computed_natural','source'):
            if a.get(f)!=z.get(f):
                return {'field':f,'at':a['e'],'old':compact(a.get(f)),'new':compact(z.get(f))}
    for f in ('paid','available','first_stop'):
        if b[f]!=m[f]:
            return {'field':f,'old':b[f],'new':m[f]}
    return None

def public_delta(m,b):
    if m['class']!=b['class']:
        return {'field':'judgment','old':[b['class'],compact(model_public(b))],
                'new':[m['class'],compact(model_public(m))]}
    old,new=model_public(b),model_public(m)
    if isinstance(old,dict) and isinstance(new,dict):
        for f in ('stop','result','sample'):
            if old.get(f)!=new.get(f):
                return {'field':f,'old':compact(old.get(f)),'new':compact(new.get(f))}
    return {'field':'ground or count','old':compact(old),'new':compact(new)}

def collect(root):
    named,dups=records(root)
    panel=[]
    summary_counts=Counter()
    field_counts=Counter()
    extra=[]
    for suite,p in files(root):
        d,err=ingest(p.read_bytes())
        for obs in ('ordinary','linked-exact'):
            k=(suite,p.name,obs)
            if k not in named:
                summary_counts['no_frozen_observation']+=1;continue
            o=named[k][2]
            b=m_frozen_slice(evaluator_v1.evaluate(d,obs)) if err is None else {'class':err[0],'cause':err[1]}
            if b['class'] in ('CAPPED','NOT RUN') or o['class']=='NOT RUN':
                summary_counts['unavailable']+=1;continue
            delta=compare_slice(b,o)
            if delta:
                summary_counts['differences']+=1;extra.append((k,delta));continue
            summary_counts['agreements']+=1
            summary_counts['agreement_'+b['class']]+=1
            if b['class']=='run':
                be,oe=b['events'],o['events']
                if [r['e'] for r in be]==[r['e'] for r in oe]:
                    field_counts['aligned_event_sequences']+=1
                else:
                    field_counts['diverged_event_sequences']+=1
                markers={tuple(r['e']):r for r in oe}
                for r in be:
                    a=markers.get(tuple(r['e']))
                    if a is None:
                        continue
                    for f in set(r)&set(a)-{'e'}:
                        field_counts[('equal_' if r[f]==a[f] else 'different_')+f]+=1
            # Invalid source bytes with no decoded doc are not runtime mutants.
            if err is None:
                panel.append((k,d,b,o))
    summary_counts['scored_document_observers']=len(panel)
    return panel,{'baseline_counts':dict(sorted(summary_counts.items())),
                  'matched_field_counts':dict(sorted(field_counts.items())),'remaining_baseline_differences':extra,
                  'metadata_reuses':dups}

def run_one(keys,panel):
    alt=module(keys)
    first={'ordinary':None,'linked-exact':None,'frozen-private':None,'unbound-model-record':None}
    counts=Counter()
    # An edit tested in this run only mutates the input document when it
    # deliberately rewrites an unadmitted offer. All other alternatives read it.
    changes_input='GROUND_HANDLES_DEFAULT_FIRST' in keys
    for (suite,file,obs),d,b,o in panel:
        n=m_frozen_slice(alt.evaluate(deepcopy(d) if changes_input else d,obs))
        if n['class'] in ('CAPPED','NOT RUN'):
            counts['mutant CAPPED']+=1
            continue
        pub=different_public(n,b)
        exact=qualified_private(n,b,o)
        desk=desk_private(n,b)
        if pub:
            counts[obs]+=1
            first[obs]=first[obs] or {'panel':suite,'file':file,'observer':obs,
                                     'change':public_delta(n,b)}
        if exact:
            counts['frozen-private']+=1
            first['frozen-private']=first['frozen-private'] or {
                'panel':suite,'file':file,'observer':obs,'change':exact}
        if desk and not exact:
            counts['unbound-model-record']+=1
            first['unbound-model-record']=first['unbound-model-record'] or {
                'panel':suite,'file':file,'observer':obs,'change':desk}
    return {'ids':list(keys),'counts':dict(sorted(counts.items())),'first':first}

def main(root, outdir):
    panel,checks=collect(root)
    (outdir/'V1-BASELINE-SUMMARY.json').write_text(jline(checks)+'\n',encoding='utf-8')
    print(jline(checks),flush=True)
    if checks['remaining_baseline_differences']:
        raise SystemExit('resolve each baseline difference before scoring')
    order=[]
    for i,r in enumerate(rows,1):
        result=run_one([r['id']],panel)
        order.append(result)
        print(i,r['id'],jline(result['counts']),flush=True)
    pair_results=[run_one([a,b],panel) for a,b,reason in PAIRS]
    result={'single':order,'pairs':pair_results}
    (outdir/'MUTATION-RESULTS.json').write_text(json.dumps(result,indent=2,ensure_ascii=False,sort_keys=True)+'\n',
                                               encoding='utf-8')
    t=Counter()
    for r in order:
        f=r['first']
        t['ordinary' if f['ordinary'] else 'linked-exact-only' if f['linked-exact'] else
          'private-only' if f['frozen-private'] else 'no-qualified-frozen-detector']+=1
    print(jline({'scored':len(order),'pairs':len(pair_results),'detections':dict(sorted(t.items()))}),
          flush=True)

if __name__=='__main__':
    main(*map(Path,sys.argv[1:3]))
