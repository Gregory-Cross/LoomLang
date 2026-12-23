# Usage: python3 -I -B compare.py BY-HAND.jsonl RECORDS.jsonl.gz EXPECTED.jsonl DOCUMENT-FOLDER [--list]
# Reads each fact of by-hand.jsonl (one leaf = one fact) in the record of the same document, for both observers.
import gzip,hashlib,json,os,sys
A=[a for a in sys.argv[1:] if a!='--list'];hand,recs,exp,docs=A
want=[json.loads(l) for l in open(hand,encoding='utf8')]
names={d['name'] for d in want}
R={}
for l in gzip.open(recs,'rt',encoding='utf8'):
    n,o,t=json.loads(l)
    if n in names: R[n,o]=t
X={}
for l in open(exp,encoding='utf8'):
    e=json.loads(l)
    if e['name'] in names: X[e['name']]=e
def ref(r): return r if isinstance(r,str) else 'canonical zero' if r==['canonical','natural-zero'] else 'formed %d'%r[1] if r[0]=='formed' else ' '.join(r)
ROW={'entry':'top.entry','local':'local.read','literal':'literal.read','call':'call.ordinary','tuple':'tuple.form','case':'case.form'}
def frag(e,p): return next((f for f in e['fragments'] if f.get('phase')==p),{})
def text(doc,pub,r):
    # the content of a reference: from the pool of the document or from the publications of the record
    if r==['canonical','natural-zero']: return '0'
    if isinstance(r,str):
        v=doc['pool'][r]
        if isinstance(v,int): return str(v)
        if v[0]=='tuple': return '⟨'+','.join(text(doc,pub,x) for x in v[1])+'⟩'
        return '%s.%d(%s)'%(v[1],v[3],text(doc,pub,v[4]))
    return pub[json.dumps(r)]
def event(doc,pub,e):
    f=e['fragments'];q=frag(e,'Quote');st=e['terminal'].get('stop');co=e['terminal'].get('commit')
    ev=e['event'];row=ROW.get(ev);sz={}
    hd=q.get('operand_headers',[]);hs=[h['contribution'] for h in hd]
    for k in('natural_add_price','natural_sub_price'):
        if k in q:
            row=ev+'.natural';p=q[k];sz=dict(a=p['left_width'],b=p['right_width'],m=p['m'],p=p['p'])
            c=frag(e,'SizePass').get('construction')
            if c is not None: sz['c']=c
    if 'wrong_kind_add_price' in q: row='add.wrong-kind';sz={'h':q['wrong_kind_add_price']['contributions']}
    if ev=='tuple': sz=dict(h=[x['contribution'] for x in q['contribution_reads']],j=q['arity'])
    if ev=='case': sz=dict(h=[x['contribution'] for x in q['contribution_reads']])
    if ev=='call': sz=dict(k=len(q['prepayment']))
    if ev=='length': row='length.tuple' if hd[0]['kind']=='tuple' else 'length.wrong-kind';sz=dict(j=hd[0].get('arity'))
    if ev=='get': row='get.inside' if frag(e,'PositionCheck').get('in_range') else 'get.other';sz={'bits(i)':hd[1]['width']}
    sizes=' '.join(k+'='+(','.join(map(str,v)) if isinstance(v,list) else str(v)) for k,v in sz.items()) or None
    out=('paid-stop' if st else 'paid') if co else 'stop-'+st['after'] if 'after' in st else 'refused-'+st['axis']
    val=txt=None
    if co:
        p=frag(e,'Commit')['publication']
        if ev=='call': val='callee %d'%p['activation']
        else:
            r=p['bindings'][0]['reference'] if ev=='entry' else p['reference'];val=ref(r)
            if ref(r).startswith('formed') and ev not in('entry','local','literal'):
                if 'slots' in p:
                    s=[text(doc,pub,x) for x in p['slots']]
                    t='⟨'+','.join(s)+'⟩' if ev=='tuple' else '%s.%d(%s)'%(p['header']['choice'],p['header']['alternative'],s[0])
                else: t=str(p['natural'] if 'natural' in p else p['arity'])
                pub[json.dumps(r)]=t
            txt=text(doc,pub,r)
    s=e['source'];bind=None
    if ev=='local': bind='commit %d'%s['bound_by_commit'] if 'bound_by_commit' in s else 'prefix %d'%s['bound_at_prefix']
    ops=q.get('prepayment',[]) if ev=='call' else s.get('operands',[])
    d=e['deficits']
    return dict(line='event',site=e['site'],visit=e['visit'],activation=e['activation'],row=row,sizes=sizes,before=e['balances_before'],request=e['requested'],
      deficits=None if d in(None,[0,0]) else d,outcome=out,after=e['settled'],commits_before=e['committed_prefix_before'],commit=co['commit_ordinal'] if co else None,
      value=val,text=txt,origins=[o['paid_event']['commit_ordinal'] if 'paid_event' in o else 'structural' for o in ops],binding=bind)
def structure(e):
    b=dict(line=e['transition'],site=e['site'],activation=e['activation'],after=e['available'])
    if e['transition']=='let-extension':
        b.update(binder=e['binder'],bound_at_prefix=e['bound_at_prefix'],value=ref(e['reference']),initializer_commit=e['initializer_paid_event']['commit_ordinal'],commits_before=e['committed_prefix'])
    else:
        tag=lambda t:None if t is None else '%s.%d'%(t[0],t[2])
        b.update(visit=e['visit'],callee_activation=e['callee_activation'],call_commit=e['call_commit_ordinal'],target=e['target'],selection=e['selection'],phase=e['phase'],
          arguments=[ref(r) for r in e['failure']['argument_references']],origins=[a['paid_event']['commit_ordinal'] for a in e['ready_arguments']],held=len(e['failure']['held']),
          rejected=[dict(rule=r['rule'],failing_position=r['failing_position'],payload_depth=r['failure']['payload_depth'],reason=r['failure']['reason'],expected=tag(r['failure'].get('expected')),
            observed=tag(r['failure'].get('observed')),accesses=len(r['accesses']),discarded=[x['binder'].split('.')[-1] for x in r['discarded_bindings']]) for r in e['rejected']])
    return b
def frames(e):
    out=[]
    for k,w in(('pending_arguments','argument'),('pending_construction','formation'),('pending_primitives','primitive')):
        for f in e.get(k,[]):
            cr={c['position']:c['contribution'] for c in f.get('contribution_reads',[])}
            done=', '.join('/'.join([ref(c['reference']),str(c['paid_event']['commit_ordinal'])]+([str(cr[c['position']])] if c['position'] in cr else [])) for c in f['completed']) or 'none'
            out.append(f"{w} {f['site']} child {f['site'].split('.')[0]}.{f['child']} position {f['position']} done {done}")
    return '; '.join(out) or None
def view(name,obs):
    doc=json.load(open(os.path.join(docs,name+'.json'),encoding='utf8'));L=[json.loads(l) for l in R[name,obs].splitlines()]
    pub={};lines=[];res={'name':name}
    for e in L[:-1]:
        lines.append(event(doc,pub,e) if e['kind']=='private-event' else structure(e))
        x=(e['terminal'].get('stop') if e['kind']=='private-event' else None)
        if x and 'after' in x: res['stop']=dict(after=x['after'],cause=x['cause'],site=x['site'],visit=x['visit'],committed_prefix=x['committed_prefix'],committed_pair=x['committed_pair'],outstanding=x['outstanding_at_stop'],frames=frames(e))
    c=L[0]['start_context'];m=c['meaning_manifest']
    res['context']=dict(admitted_input=ref(c['admitted_input']),entry_reference=ref(L[0]['source']['reference']),canonical_zero='canonical' if 'canonical_zero' in c else None,
      coverage=' '.join(f'{k}={v}' for k,v in m['head_coverage'].items()) or None,possible=' '.join(m['possible_effects']) or None)
    p=L[-1]['projection'];acc=[]
    for a in L[-1]['private_projection_accesses']:
        acc.append({'natural-payload':'N','construction-header':'H','construction-slot':'S%s'%a.get('position')}[a['access']]+('@%d'%a['failure_argument'] if 'failure_argument' in a else ''))
    if 'result' in p: k,v='result',str(p['result'])
    elif 'failure' in p: y=p['failure']['payload'];k,v='failure',y['definition']+': '+', '.join(map(str,y['arguments']))
    else: k='stop-'+next(iter(p['stop']));v=next(iter(p['stop'].values()))
    res['projection']=dict(kind=k,content=v,accesses=' '.join(acc) or None,selected_debit=p.get('selected_debit'),available=p.get('available'))
    res['lines']=lines;res['line_count']=len(L);return res
def leaves(x,p=''):
    if isinstance(x,dict):
        for k in x: yield from leaves(x[k],p+'/'+k)
    elif isinstance(x,list) and x and isinstance(x[0],dict):
        for i,v in enumerate(x,1): yield from leaves(v,p+'/%d'%i)
    else: yield p,x
facts=equal=0;diff=[]
for d in want:
    for obs in('ordinary','linked-exact'):
        t=R[d['name'],obs];assert hashlib.sha256(t.encode()).hexdigest()==X[d['name']]['decided'][obs]['sha256'],'record is not the one in expected.jsonl'
        h=json.loads(json.dumps(d))
        if obs=='ordinary': h['projection']['selected_debit']=h['projection']['available']=None
        a=dict(leaves(h));b=dict(leaves(view(d['name'],obs)))
        for k in sorted(a.keys()|b.keys()):
            facts+=1
            if k in a and k in b and a[k]==b[k]: equal+=1
            else: diff.append((d['name'],obs,k,a.get(k,'ABSENT'),b.get(k,'ABSENT')))
for x in diff: print('DIFFERENT',*x[:3],'| by hand:',json.dumps(x[3],ensure_ascii=False),'| record:',json.dumps(x[4],ensure_ascii=False))
print('documents',len(want),'streams',2*len(want),'facts',facts,'equal',equal,'different',len(diff))
sys.exit(1 if diff else 0)
