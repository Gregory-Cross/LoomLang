"""Bind expected streams through their own CONTROLS, compare semantic slices.

Do not use any cited offer, ledger, image, receipt or reference input that is
not part of this packet's verified roster. Production/development metadata
duplicates the same frozen stream, so the unit is (suite, source, observer).
"""
from collections import Counter
from pathlib import Path, PurePosixPath
import hashlib
import json
import re
import sys
from blind_panel import files,ingest,summary,PANEL,REL
from evaluator_v0 import evaluate

def norm(x):
    return json.loads(json.dumps(x,ensure_ascii=False))

def jline(d):
    return json.dumps(d,sort_keys=True,ensure_ascii=False,separators=(',',':'))

def bound(root, row, folder, suffix):
    rel=row['path']
    p=PurePosixPath(rel)
    assert len(p.parts)==2 and p.parts[0]==folder and p.suffix==suffix,rel
    assert re.fullmatch(r'[A-Za-z0-9_.+-]+',p.name),rel
    data=(root/rel).read_bytes()
    assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256'],rel
    return data

def printed(v):
    if type(v) is int:
        return v
    if isinstance(v,list):
        return [printed(x) for x in v]
    if not isinstance(v,str):
        return v
    # Parse only the surface subset of EDITION 130, validating the full text.
    n=len(v)
    def term(i,depth):
        if depth>192:
            raise ValueError('projection depth')
        none='option.0(⟨⟩)'
        if v.startswith(none,i):
            return {'none':[]},i+len(none)
        if i<n and v[i]=='⟨':
            i+=1
            a=[]
            while i<n and v[i]!='⟩':
                if a:
                    if v[i]!=',':
                        raise ValueError('tuple separator')
                    i+=1
                while i<n and v[i]==' ':
                    i+=1
                x,i=term(i,depth+1)
                a.append(x)
            if i==n:
                raise ValueError('tuple termination')
            return a,i+1
        j=i
        while j<n and v[j] in '0123456789':
            j+=1
        if i==j:
            raise ValueError('surface form')
        return int(v[i:j]),j
    x,i=term(0,0)
    assert i==n
    return x

def event_signature(r):
    return r['definition'],r['occurrence'],r['visit']

def anchor_model(e):
    d,s,n=e[:3]
    if s=='[entry]':
        s='entry'
    return [d,s,n]

def reference_model(r):
    return list(r) if isinstance(r,tuple) else r

def projected_event(r):
    """Comparable fields cross-check origin of mutation changes without wire claims."""
    fs=r['fragments']
    q=fs[0]
    st=next((f for f in fs if f['phase']=='Stage'),{})
    pp=st
    pos=next((f for f in fs if f['phase']=='PositionCheck'),{})
    acc=[]
    for f in (pos,st):
        for a in f.get('accesses',[]):
            if a.get('access')=='index-value':
                acc.append('position-payload')
            elif a.get('access')=='field-slot':
                acc.append(['slot',a.get('index')])
    if 'terminal' not in r:
        return None
    phase_seq=[x['phase'] for x in fs]
    # Generic holds called Hold in fixed records and FullHold in some rows.
    phase_seq=['FullHold' if a=='Hold' else a for a in phase_seq]
    if r['event']=='entry':
        op='top'
    else:
        op=r['event']
    route={'in-range':'inside','out-of-range':'outside','wrong-kind':'wrong-kind'}.get(st.get('route'))
    requested=r.get('requested')
    if requested is None:
        requested=q.get('requested')
    obj={'e':list(event_signature(r)),'op':op,'pre':r['balances_before'],'post':r['settled'],
          'debit':r['event_debit'],'prefix':r.get('committed_prefix_before'),
          'phases':phase_seq,'activation':r.get('activation') if op!='top' else 1}
    if isinstance(requested,list):
        obj['q']=requested
    if 'stop' in r['terminal']:
        obj['axis']=r['terminal']['stop']['axis']
        if 'deficits' in r and all(type(z) is int for z in r['deficits']):
            wd,cd=r['deficits']
            obj['deficits']=[wd,[cd,cd]]
        evidence=next((f['width_evidence'] for f in fs if 'width_evidence' in f),None)
        if evidence is not None:
            def endpoints(z):
                return [z['lower'],z['upper']] if z['kind']=='interval' else [min(z['members']),max(z['members'])]
            obj['width_enclosure']=endpoints(evidence['possible_widths'])
            dw=r['deficits'][0]
            obj['deficits']=[dw,endpoints(evidence['deficit_image'])]
    if isinstance(st.get('reference'),(str,list)):
        obj['result']=st['reference']
    if 'interned' in st:
        obj['interned']=st['interned']
    if 'route' in st and route is not None:
        obj['route']=route
    if op in ('get','length') and st:
        obj['accesses']=acc
    if 'operand_headers' in q:
        obj['headers']=[[('none' if a.get('builtin_none') else a['kind']),a['contribution']] for a in q['operand_headers']]
    if 'prepayment' in q:
        obj['assigned']=[list(event_signature(a['paid_event'])) for a in q['prepayment']]
    if op=='call' and st.get('bindings'):
        obj['bound_positions']=[a['reference'] for a in st['bindings']]
    if 'source' in r and op in ('local','literal'):
        src_key='binder' if op=='local' else 'literal'
        if src_key in r['source']:
            obj['source']=r['source'][src_key]
    if op in ('length','add','sub') and st and 'natural' in st:
        obj['computed_natural']=st['natural']
    if 'slots' in st:
        obj['slots']=st['slots']
    if q.get('contribution_reads') is not None:
        obj['contributions']=[s['contribution'] for s in q['contribution_reads']]
    src=r.get('source',{})
    if 'operands' in src:
        # Commit ordinal itself is authoritative; map position origins by site+visit.
        obj['operand_origins']=[[a.get('reference'),
                                 list(event_signature(a['paid_event'])) if a.get('paid_event') else None]
                                for a in src['operands']]
    for label,value in (('size_reached','SizePass' in phase_seq),('release','Release' in phase_seq)):
        obj[label]=value
    return obj

def frozen_record(r,st,er):
    lines=[json.loads(line) for line in st.splitlines()]
    ev=[x for x in lines if x.get('kind')=='private-event']
    projection=[x for x in lines if x.get('kind')=='public-projection']
    pre=[x for x in lines if x.get('kind')=='pre-entry']
    if 'source' not in r:
        raise ValueError('missing source binding')
    if r['exit']==0 and len(projection)==1 and not pre:
        u=projection[0]['projection']
        if 'result' in u:
            try: pub={'result':printed(u['result'])}
            except (AssertionError,ValueError):
                return {'class':'NOT RUN','cause':'unmodeled projection surface'}
        elif 'stop' in u and u['stop'].get('axis') in ('work','construction'):
            pub={'stop':u['stop']['axis']}
        else:
            return {'class':'NOT RUN','cause':'unmodeled projected host/resource stop'}
        if r['observer']=='linked-exact':
            pub['sample']=[u['selected_debit'],u['available']]
        first=next((x for x in ev if 'stop' in x.get('terminal',{})), None)
        out={'class':'run','public':pub,'paid':sum('commit' in x.get('terminal',{}) for x in ev),
             'available':ev[-1]['settled'] if ev else None,
             'first_stop':list(event_signature(first)) if first is not None else None,
             'events':[projected_event(x) for x in ev]}
    elif r['exit']==0 and len(pre)==1 and not ev and not projection:
        r0=pre[0]['report']
        out={'class':'pre-entry','ground':[r0['category'],r0['detail']],'report':r0}
    elif r['exit']==2 and not lines:
        s=er.decode('utf-8','replace').strip()
        m=re.search(r'(?i)(?:multiple|independent)[^\n]*?(\d+)\b',s)
        if m is None:
            m=re.search(r'(?i)\b(\d+) (?:independent |pre-entry )?(?:grounds|faults)\b',s)
        out={'class':'multiple-grounds','count':int(m[1])} if m else {'class':'document-error'}
        out['diagnostic']=s[:250]
    else:
        out={'class':'NOT RUN','cause':'unmodeled intake/host/transport evidence','exit':r['exit']}
    return out

def records(iroot):
    named={}
    duplicates=0
    for panel in PANEL:
        base=iroot/REL/panel
        controls=json.loads((base/'CONTROLS.json').read_bytes())['rows']
        for r in controls:
            s=PurePosixPath(r['source']['path'])
            key=(panel,s.name,r['observer'])
            signature=(r['source'],r['stream'],r['reference_stderr'],r['exit'])
            if key in named:
                assert named[key][0]==signature,key
                duplicates+=1
                continue
            bound(base,r['source'],'starts','.json')
            st=bound(base,r['stream'],'streams','.jsonl')
            er=bound(base,r['reference_stderr'],'streams','.stderr')
            named[key]=(signature,r,frozen_record(r,st,er))
    return named,duplicates

def model_public(m):
    if m['class']=='run':
        return m['public']
    if m['class']=='pre-entry':
        return m['grounds'][0][:2]
    if m['class']=='multiple-grounds':
        return m['count']
    return None

def compare_slice(m,o):
    klass=m['class']
    if klass!=o['class']:
        return {'class':(klass,o['class'])}
    if klass=='run':
        d={k:(m[k],o[k]) for k in ('public','paid','available') if m[k]!=o[k]}
        ms=anchor_model(m['first_stop']) if m['first_stop'] is not None else None
        if ms!=o['first_stop']:
            d['first_stop']=(ms,o['first_stop'])
        return d
    if klass=='pre-entry' and m['grounds'][0][:2]!=o['ground']:
        return {'ground':(m['grounds'][0][:2],o['ground'])}
    if klass=='multiple-grounds' and m['count']!=o['count']:
        return {'count':(m['count'],o['count'])}
    return {}

def main(iroot, outpath):
    named,dups=records(iroot)
    counts=Counter()
    v0={}
    with open('V0-PANEL.jsonl',encoding='utf-8') as f:
        for line in f:
            a=json.loads(line);v0[a['panel'],a['file'],a['observer']]=a['prediction']
    reason=Counter()
    with outpath.open('w',encoding='utf-8',newline='\n') as f:
        for panel,p in files(iroot):
            d,err=ingest(p.read_bytes())
            for obs in ('ordinary','linked-exact'):
                k=(panel,p.name,obs); predicted=v0[k]
                rr=named.get(k)
                if rr is None:
                    status='NO FROZEN OBSERVATION'; delta={};expected=None
                else:
                    o=rr[2]
                    expected={k:v for k,v in o.items() if k!='events'}
                    delta=compare_slice(predicted,o)
                    if o['class']=='NOT RUN' or predicted['class'] in ('NOT RUN','CAPPED'):
                        status='UNAVAILABLE'
                        reason[(predicted.get('cause',''),o.get('cause',''))]+=1
                    else:
                        status='DIFF' if delta else 'AGREES'
                counts[panel,status]+=1
                row={'panel':panel,'file':p.name,'observer':obs,'status':status,
                     'blind':predicted,'recorded':expected,'difference':delta}
                f.write(jline(row)+'\n')
    result={'bound_observations':len(named),'deduplicated_metadata_rows':dups,
            'panel_counts':[(*k,n) for k,n in sorted(counts.items())],
            'unavailable_reasons':[(*k,n) for k,n in sorted(reason.items())]}
    print(jline(result))

if __name__=='__main__':
    main(*map(Path,sys.argv[1:3]))
