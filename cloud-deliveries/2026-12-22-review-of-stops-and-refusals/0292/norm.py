"""Evaluator records of one run -> rows in the form of REPORT.md part 3, and page checks on one run. Written for this review; imports nothing of the author's."""
import json
ROW={'entry':'top.entry','local':'local.read','literal':'literal.read','call':'call.ordinary','case':'case.form','tuple':'tuple.form'}
class Bad(Exception): pass
def must(ok,why):
    if not ok: raise Bad(why)
def tail_self(prog,d,o):
    """Is site o of definition d a call of d in whole-result position?"""
    D=prog['definitions'][d]; S=D['sites']
    def go(x):
        n=S[x]
        if n[0]=='let': return go(n[2])
        if n[0]=='case_of': return set().union(*[go(b[1]) for b in n[3]],go(n[4]) if n[4] else set())
        return {x}
    roots=[D['root']] if 'root' in D else [r['body'] for r in D['rules']]
    return S[o][0]=='call' and S[o][1]==d and any(o in go(r) for r in roots)
def pval(pool,k):
    a=pool[k]
    if isinstance(a,int): return a
    if a[0]=='natural': return sum(int(c)<<i for i,c in enumerate(a[2]))
    if a[0]=='tuple': return ['tuple',[pval(pool,x) for x in a[1]]]
    return ['case',a[1],a[3],pval(pool,a[4])]
def rows(doc,recs):
    """All rows but the projection. depth is worked out here: the evaluator prints none."""
    prog=doc['program']; made={}; res={}; depth={1:1}; out=[]
    def val(r):
        k=json.dumps(r)
        if isinstance(r,str) and r in doc['pool']: return pval(doc['pool'],r)
        if r==['builtin','none']: return ['case','option',0,['tuple',[]]]
        if r==['builtin','empty-tuple']: return ['tuple',[]]
        must(k in made,'unknown reference '+k); return made[k]
    for r in recs[:-1]:
        d,o,v=r['definition'],r['occurrence'],r['visit']; act=r['activation'] or 1
        if r['kind']=='private-event':
            fr={f['phase']:f for f in r['fragments']}; pre=[]
            ev=r['event']; stop=r['terminal'].get('stop'); com=r['terminal'].get('commit')
            if ev=='call':
                pp=fr.get('Quote',{}).get('prepayment')
                if pp is None: vals=[val(res[(d,c,act)]) for c in r['source']['child_sites']]
                else: vals=[val(p['reference']) for p in pp]; pre=[p['paid_event']['commit_ordinal'] for p in pp]
            elif ev in('case','tuple'): vals=[val(p['reference']) for p in r['source']['operands']]
            elif ev in('entry','local','literal'): vals=[val(r['source']['reference'] if 'reference' in r['source'] else fr['Stage']['reference'])]
            else: vals=None
            if com:
                p=fr['Commit']['publication']
                if 'reference' in p:
                    if p.get('interned') is False and isinstance(p['reference'],list) and 'header' in p:
                        h=p['header']; made[json.dumps(p['reference'])]=['tuple',[val(x) for x in p['slots']]] if h['kind']=='tuple' else ['case',h['choice'],h['alternative'],val(p['slots'][0])]
                    res[(d,o,act)]=p['reference']
                if ev=='call': depth[p['activation']]=depth[act]+(0 if tail_self(prog,d,o) else 1)
            term=stop['after'] if stop and 'after' in stop else stop['axis'] if stop else 'paid'
            q=r['requested']; ds=r['deficits'] if stop and 'axis' in stop else None
            out.append(['event',d,o,v,act,depth[act],ROW.get(ev,ev),q,r['event_debit'],r['settled'],r['committed_prefix_before'],pre,vals,term,ds,r['holds_released']])
        elif r['transition']=='rule-selection':
            va=[val(x['reference']) for x in r['ready_arguments']]
            if r['selection']=='unreached': out.append(['match',d,o,v,act,depth[act],r['target'],'unreached',va,[],None,r['committed_prefix']]); continue
            tries=[[t['rule'],[t['failing_position'],t['failure']['payload_depth'],t['failure']['reason']],[[b['binder'].split('.')[-1],val(b['reference'])] for b in t['discarded_bindings']]] for t in r['rejected']]
            ch=None
            if r['selection']=='matched':
                s=r['selected']; ch=s['rule']; tries.append([ch,None,[[b['binder'].split('.')[-1],val(b['reference'])] for b in s['substitution']]])
            na=r['callee_activation']; out.append(['match',d,o,v,act,depth[act],r['target'],[na,depth[na],'jump' if tail_self(prog,d,o) else 'call'],va,tries,ch,r['committed_prefix']])
        elif r['transition']=='analysis-enter': out.append(['analysis-enter',d,o,v,act,depth[act],r['committed_prefix']])
        elif r['transition']=='analysis-select': 
            so=r['subject_origin']; out.append(['analysis-select',d,o,v,act,depth[act],r['selection'].get('position'),val(r['subject_reference']),so.get('commit_ordinal') if isinstance(so,dict) else so,r['committed_prefix']])
        elif r['transition']=='analysis-subject-cut': out.append(['subject-cut',d,o,v,act])
        else: out.append([r['transition'],d,o,v,act,depth[act]])
    return out
def fold(row):
    """The author joins the evaluator's reasons into one word."""
    if row[0]=='match': row=row[:9]+[[[a,[b[0],b[1],'tag-or-kind'] if b and b[2] in('different-tag','not-a-case') else b,c] for a,b,c in row[9]]]+row[10:]
    return row
def summary(doc,recs):
    p=recs[-1]['projection']; ev=[r for r in recs if r['kind']=='private-event']; l=ev[-1]; g=[doc['grant']['W'],doc['grant']['C']]
    kind='return' if 'result' in p else 'failure' if 'failure' in p else p['stop'].get('axis') or 'interrupt'
    s=dict(ending=kind,paid=l['committed_prefix_after'],spent=[a-b for a,b in zip(g,l['settled'])],available=l['settled'],result=p.get('result'))
    if kind=='failure': s['failure']=p['failure']
    if 'stop' in l['terminal']:
        t=l['terminal']['stop']; s['place']=[t['definition'],t['occurrence'],t['visit']]; s['phase']=t['phase']
        if 'after' in t: s.update(after=t['after'],outstanding=t['outstanding_at_stop'],cause=t['cause'],released=l['holds_released'])
        else: s['deficits']=l['deficits']
    s['cuts']=[[r['definition'],r['occurrence'],r['visit']] for r in recs if r.get('transition')=='analysis-subject-cut']
    s['match']=[r['selection'] for r in recs if r.get('transition')=='rule-selection']
    if 'selected_debit' in p: s['linked']=[p['selected_debit'],p['available']]
    return s
BQ={'after','cause','phase','site','definition','occurrence','visit','committed_prefix','committed_pair','outstanding_at_stop'}
def page(doc,recs,obs):
    """What EDITION.md:51, :69, :117-128 and B04, B08 say about any stream of these programs. Raises Bad."""
    g=[doc['grant']['W'],doc['grant']['C']]; sch=doc['context']['schedule']; bal=g; n=0; last=[0,0]; sample=None; open_=[]; done=False; calls={}; ended=None; cutq=None; used=set()
    must([r['kind'] for r in recs].count('public-projection')==1 and recs[-1]['kind']=='public-projection','one projection, last')
    for r in recs[:-1]:
        must(r['observer']==obs,'observer'); must(r['start_context']['schedule']==sch,'schedule echoed')
        k=(r['definition'],r['occurrence'],r['visit'],r['activation'])
        if r['kind']=='private-event':
            must(ended is None,'event after the end'); fr=r['fragments']; ph=[f['phase'] for f in fr]; t=r['terminal']; st=t.get('stop')
            must(r['balances_before']==bal and r['committed_prefix_before']==n,'balance before'); must(r['outstanding']==[0,0],'final outstanding')
            target=sch!='no-external-interruption' and sch['selection']==list(k[:3])
            for p in (fr[0].get('prepayment') or [] if fr else []):
                e=p.get('paid_event'); must(e and e['commit_ordinal']<=n and e['commit_ordinal'] not in used,'producer'); used.add(e['commit_ordinal'])
            q=r['requested']
            if st and st.get('after')=='before-quote':
                must(target and set(st)==BQ,'before-quote keys'); must(fr==[] and r['requested'] is None and r['attempted_debit'] is None and r['deficits'] is None and r['debit_attempted'] is False and not r['holds_reached'] and not r['holds_released'] and r['event_debit']==[0,0] and st['outstanding_at_stop']==[0,0] and 'commit' not in t,'before-quote empty')
            else:
                must(not(target and sch['after']=='before-quote'),'before-quote missed')
                short=[max(0,(a or 0)-b) for a,b in zip(q,bal)] if q[1] is not None else None
                if st and 'axis' in st:
                    must('commit' not in t and r['event_debit']==[0,0],'refusal pays nothing')
                    if short: must(short!=[0,0] and st['axis']==('work' if short[0] else 'construction') and r['deficits']==short,'axis and deficits')
                    must('FullHold' not in ph and 'Stage' not in ph,'no full hold on refusal'); must(r['holds_released']==r['holds_reached'],'work hold released once')
                else:
                    must(short==[0,0],'paid though short')
                    if st and st['after']=='hold':
                        must(target and set(st)==BQ|{'scheduled_stage'} and st['scheduled_stage']=='after_full_hold','hold keys'); must(ph[-3:]==['FullHold','HostStop','Release'] and ph.count('Release')==1 and r['holds_released']==[q]==[st['outstanding_at_stop']] and 'commit' not in t and r['event_debit']==[0,0] and 'Stage' not in ph,'hold released once')
                    else:
                        must(not(target and sch['after']=='hold'),'hold missed'); must(ph[-1]=='Commit' and r['event_debit']==q and not r['holds_released'] and 'commit' in t,'paid')
                        n+=1; last=q; bal=[a-b for a,b in zip(bal,q)]
                        if st: must(target and set(st)==BQ|{'scheduled_stage'} and st['scheduled_stage']=='after_commit' and st['outstanding_at_stop']==[0,0],'commit keys')
                        else: must(not(target and sch['after']=='commit'),'commit missed')
                        if list(k[:3])==doc['selection']: sample=[q,bal]
            must(r['settled']==bal and r['committed_prefix_after']==n and r['latest_debit']==last,'balance after')
            if st:
                if 'after' in st: must(st['cause']==sch['cause'] and st['committed_prefix']==n and st['committed_pair']==[a-b for a,b in zip(g,bal)] and [st['definition'],st['occurrence'],st['visit']]==sch['selection'] and st['site']==st['definition']+'.'+st['occurrence'],'stop place and prefix')
                ended='stop'; cutq=open_[::-1]
            if r['event']=='call':
                T=r['source']['target']; ruled='rules' in doc['program']['definitions'][T]
                if ruled and (not st or 'axis' in st): calls[k]='unreached' if st else 'tried'
        else:
            tr=r['transition']; must(r['committed_prefix']==n and r['available']==bal,'structure balance')
            if tr=='rule-selection':
                want=calls.pop(k,None); must(want is not None,'matcher line without a ready call'); must((r['selection']=='unreached')==(want=='unreached'),'matcher kind')
                if r['selection']=='unmatched': ended='failure'
                elif want=='tried':
                    R=[x['rule'] for x in r['rejected']]+[r['selected']['rule']]; must(R==list(range(len(R))),'heads in order')
            elif tr=='analysis-enter': must(ended is None,'enter after end'); open_.append(k)
            elif tr=='analysis-select': must(ended is None and open_ and open_[-1]==k,'select closes innermost'); open_.pop()
            elif tr=='analysis-subject-cut': must(ended=='stop' and cutq and cutq.pop(0)==k,'cut order')
            elif tr!='let-extension': raise Bad('unknown '+tr)
    must(not calls,'matcher line missing'); must(not cutq,'cut missing')
    p=recs[-1]['projection']; acc=recs[-1]['private_projection_accesses']; last=[r for r in recs if r['kind']=='private-event'][-1]
    if ended=='stop':
        st=last['terminal']['stop']; must(p['stop']==({'cause':st['cause']} if 'after' in st else {'axis':st['axis']}) and 'result' not in p and 'failure' not in p and acc==[],'projection of a stop')
    elif ended=='failure': must('failure' in p and p['failure']['held']==[] and 'stop' not in p,'projection of a failure')
    else: must('result' in p and 'stop' not in p and not open_,'projection of a return')
    if obs=='linked-exact': must([p['selected_debit'],p['available']]==(sample or [[0,0],bal]),'sample')
    else: must('selected_debit' not in p and 'available' not in p,'ordinary has no sample')
def strip(x):
    if isinstance(x,dict): return {k:strip(v) for k,v in x.items() if k not in('observer','selected_debit','available') or (k=='available' and 'kind' in x)}
    return [strip(y) for y in x] if isinstance(x,list) else x
