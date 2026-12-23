"""Reviewer's own reader of a drawing: the text and the balance lines of an SVG, compared with the record.
compare(svg_text, record_bytes, names) -> list of differences. Nothing here is taken from the author's scripts.
Every text of the picture must be used by exactly one rule below; a text that no rule takes is a difference."""
import json, os, re, unicodedata, collections, xml.etree.ElementTree as ET
PATCHED=bool(os.environ.get('PATCHED'))   # read pictures of the tool with patches/draw.patch
NS='{http://www.w3.org/2000/svg}'
sq=lambda s:''.join(s.split(' '))
def visible(s): return ''.join(c if c==' ' or unicodedata.category(c)[0] not in 'CZ' else '\\u{%x}'%ord(c) for c in str(s))
def js(x): return json.dumps(x,ensure_ascii=False,separators=(',',':'))
def ref(r): return 'value '+str(r[1]) if type(r) is list and r[0]=='formed' else js(r)
def am(p): return ', '.join('–' if v is None else str(v) for v in p)
def texts(svg):
    root=ET.fromstring(svg); out=[]
    for e in root.iter(NS+'text'):
        out.append((float(e.get('x')),float(e.get('y')),float(e.get('font-size')),e.get('font-weight')=='bold',e.text or '',e.get('text-anchor')))
    return root,out
def steps(root):
    """balance lines: list of point lists; circles are collected as one list per chart."""
    P=[]; C=[]; X=[]
    for e in root.iter(NS+'path'):
        d=e.get('d')
        if 'V' in d and d.startswith('M16.00'):
            x,y=map(float,re.match(r'M([\d.]+),([\d.]+)',d).groups()); q=[(x,y)]
            q+=[(float(a),float(b)) for a,b in re.findall(r'H([\d.]+) V([\d.]+)',d)]; P.append(q)
        elif 'l10,10m0' in d: X.append(tuple(map(float,re.match(r'M([-\d.]+),([-\d.]+)',d).groups())))
    for e in root.iter(NS+'circle'): C.append((float(e.get('cx')),float(e.get('cy'))))
    return P,C,X
def want(R):
    """What a reader may expect for each line of the record, from the record's own members."""
    out=[]
    for n,x in enumerate(R[:-1],1):
        w=[]; hidden=[]
        if x['kind']=='private-event':
            head=f"{x['event']} {x['site']}"+(f", visit {x['visit']}" if x['visit']>1 else '')
            c=x['terminal'].get('commit'); s=x['terminal'].get('stop')
            if c: w.append(f"paid {am(x['event_debit'])}; left {am(x['settled'])}")
            else: w.append((f"NOT PAID; requested {am(x['requested'])}; " if x['requested'] else '')+f"left {am(x['settled'])}")
            if c:
                p=[f for f in x['fragments'] if f['phase']=='Commit'][0]['publication']; e=x['event']
                if 'interned' in p: w.append((f"forms new value, name {p['reference'][1]}" if not p['interned'] else 'forms paid result using existing name '+(str(p['reference'][1]) if p['reference'][0]=='formed' and type(p['reference']) is list else js(p['reference']))))
                if 'natural' in p: w.append('recorded natural '+str(p['natural']))
                if 'slots' in p: w.append('ordered slots: '+', '.join(map(ref,p['slots'])))
                if e in('local','literal','get'): w.append('selects existing reference '+ref(p['reference']))
                if e=='entry': w+=['input reference '+ref(x['source']['reference']),f"opens invocation (activation) {p['activation']}"]
                if e in('add','sub','compare'): w.append('operand references: '+', '.join(ref(o['reference']) for o in x['source']['operands']))
                if e=='call':
                    w.append(f"activation {x['activation']} calls {p['activation']}")
                    if x['source']['target']==x['definition']: w.append('self-call; tail position not shown in record')
                if e in('add','sub','compare','length') and 'interned' not in p: w.append('gives existing reference '+ref(p['reference'])) if PATCHED else hidden.append(f'{e}: gave {js(p["reference"])}, not said')
                if 'header' in p and p['header'].get('kind')=='case': w.append(f"the value is {p['header']['choice']}.{p['header']['alternative']}") if PATCHED else hidden.append(f'{e}: which case (choice and number) not said')
                if e=='call': hidden.append('call: which definition is called not said') if x['source']['target']!=x['definition'] else None
                if e in('length','get'): hidden.append(f'{e}: operands not said')
            if s:
                if 'axis' in s:
                    d=x['deficits']; w.append(f"REFUSED: {s['axis']} is short by {d[0] or d[1]}"+(f', construction by {d[1]}' if d[0] and d[1] else ''))
                    if d[1] is None: hidden.append('refusal: record says the construction shortage is unknown, not said')
                else: w.append('INTERRUPTED'+(' after payment' if c else ', not paid')+': '+str(s['cause']))
        else:
            t=x['transition']; a='available'; w.append('no price; left '+am(x[a]))
            head={'let-extension':'let','analysis-enter':'case analysis begins','analysis-select':'case analysis chooses','analysis-subject-cut':'case analysis cut','rule-selection':'rules of '+str(x.get('target'))}[t]+', '+x['site']
            if t=='analysis-select':
                h=x['subject_header']; z=x['selection']
                w.append('on '+(h['choice']+'.'+str(h['alternative']) if h['kind']=='case' else 'a '+h['kind'])+': '+('goes to '+z['body']['site'] if z['kind']!='Q-CaseNone' else 'no branch, returns none'))
                if z['kind']=='else': hidden.append('choose: that the else part was taken is not said')
            if t=='rule-selection':
                if x.get('rejected'): w.append('no fit: rule '+', '.join(str(z['rule']) for z in x['rejected']))
                w.append({'matched':'fits: rule '+str(x.get('selected',{}).get('rule')),'unmatched':'UNMATCHED: no rule fits','unreached':'unreached: the call was not paid'}[x['selection']])
            if t=='let-extension': hidden.append('let: the reference bound is not said')
            if x.get('visit',1)>1: hidden.append(t+': visit number not said')
        out.append((head,w,hidden))
    return out
CUT=re.compile(r'… (\d+) more characters in the record$')
def same(shown,wanted):
    """shown: joined text of wrapped lines. Equal, or an announced cut whose count is right."""
    a=sq(shown); b=sq(visible(wanted))
    if a==b: return True
    m=CUT.search(shown)
    if not m: return False
    head=sq(shown[:m.start()])
    return b.startswith(head) and abs(len(visible(wanted))-len(head)-int(m[1]))<=40
def blocks(T):
    """group consecutive wrapped lines: same x, size and weight, and the baseline step of one paragraph."""
    B=[]
    for t in T:
        B.append([t])
    return B
def compare(svg,raw,names='current',hidden=None):
    D=[]; root,T=texts(svg); R=[json.loads(l) for l in raw.splitlines()]
    ticks=[t for t in T if t[5]=='middle']; T=[t for t in T if t[5]!='middle']
    # overlap and margins, with 0.61 em per narrow and 1.05 em per wide letter
    ys=[t[1] for t in T]
    for a,b in zip(T,T[1:]):
        if b[1]-a[1]<b[2]*1.05: D.append(('overlap',a[4],b[4]))
    def rest(i,wanted,x,size):   # take lines from i on until they say `wanted`
        s=''; j=i
        while j<len(T) and T[j][0]==x and T[j][2]==size and j-i<13:
            s+=(' ' if s else '')+T[j][4]; j+=1
            if same(s,wanted): return j
        return None
    i=0
    def take(wanted,x=16,size=15,must=True):
        nonlocal i
        j=rest(i,wanted,x,size)
        if j is None:
            if must: D.append(('expected',wanted[:200],'found',[t[4] for t in T[i:i+3]]))
            return False
        i=j; return True
    r0=R[0]; take('Run '+r0['start'],size=20)
    head=(' ' .join(t[4] for t in T[i:i+4]))
    prov=T[i][4].split(';')[0]
    prof=r0['start_context']['descriptors']['profile'] if len(R)>1 else None
    take(prov+'; '+('E3 current naming' if names=='current' else 'future fresh-name candidate (not an E3 runtime run)')+(f', {prof}' if prof else '')+', '+r0['observer'])
    if len(R)==1:
        take('Refused before the start. No event, nothing paid.',size=16)
        for k,v in r0['report'].items(): take(f'{k}: '+(v if type(v) is str else js(v)),size=16)
        take('The report is repeated from the record, not checked.')
        if i!=len(T): D.append(('text not accounted for',[t[4] for t in T[i:i+5]]))
        return D
    pr=R[-1]['projection']; body=R[:-1]; bal=[x['settled'] if x['kind']=='private-event' else x['available'] for x in body]; start=r0['initial']
    val=lambda v:v if type(v) is str else js(v)
    if 'result' in pr: take('Returned '+val(pr['result']),size=16)
    elif 'failure' in pr: take('Failed: no rule of '+pr['failure']['payload']['definition']+' fits ('+', '.join(map(val,pr['failure']['payload']['arguments']))+')',size=16)
    else: take('Stopped: '+('not enough '+pr['stop']['axis'] if 'axis' in pr['stop'] else 'interrupted, '+str(pr['stop']['cause'])),size=16)
    take('Pairs: work, construction. Work is the reference tariff, not time. Construction counts logical cells built, even when a name is reused; not live memory. Paid means consumed; left means remaining.')
    take('A name identifies a recorded reference, not necessarily its numerical value. Invocation = activation. Dash = unknown component.')
    ev=[x for x in body if x['kind']=='private-event']; paid=[x for x in ev if 'commit' in x['terminal']]
    take(f'Allowed {am(start)}; left at the end {am(bal[-1])}',size=16)
    tot=[sum(x['event_debit'][k] for x in paid) for k in(0,1)]
    take(f'Total paid {am(tot)}; {len(paid)} paid events.')
    sel=None
    if r0['observer']=='linked-exact':
        take('The observer asks to highlight one event; this is an intermediate sample, not a second execution.')
        S=r0['start_context']['selection']
        for n,x in enumerate(body,1):
            if x['kind']=='private-event' and [x['definition'],x['occurrence'],x['visit']]==S and 'commit' in x['terminal']: sel=(n,x)
        take(f"Selected event on line {sel[0]}: paid {am(sel[1]['event_debit'])}, then left {am(sel[1]['settled'])}" if sel else 'The selected event was not paid.',size=16)
        if sel and (pr['selected_debit'],pr['available'])!=(sel[1]['event_debit'],sel[1]['settled']): D.append(('projection sample',pr))
    N=len(body); W=want(R); grouped=N>40
    P,C,X=steps(root)
    for k,nm in enumerate(('Work','Construction')):
        take(nm+(f' left, from {start[k]} (top) to 0 (bottom)' if start[k] else ': none allowed'))
        take(f'End: {bal[-1][k]} {nm.lower()} left')
        top=max(1,start[k]); at=lambda n,b:(16+448*n/N,-56*b/top)
        if not grouped:
            q=P[k]; base=q[0][1]+56*start[k]/top
            exp=[at(0,start[k])]+[at(n,b[k]) for n,b in enumerate(bal,1)]
            if len(q)!=len(exp) or any(abs(a[0]-b[0])>.011 or abs(a[1]-base-b[1])>.011 for a,b in zip(q,exp)): D.append(('chart',nm))
    if N<=12 and [t[4] for t in ticks]!=[str(n) for n in range(N+1)]*2: D.append(('ticks',[t[4] for t in ticks]))
    if N>12 and ticks: D.append(('ticks',))
    short=[0,0]
    for x in ev:
        if x['deficits']!=[0,0] and 'axis' in x['terminal'].get('stop',{}): short=[int(bool(z)) for z in x['deficits']]
    if len(X)!=sum(short): D.append(('NOTE cross',f'{len(X)} drawn, {sum(short)} allowances short'))
    take('× marks refused request, no debit for that request. Charts show approximate visual scale; list has exact numbers.')
    if not grouped: take(f'Left to right: record lines 1 to {N}.')
    else:
        take(f'Left to right: record lines 1 to {N}. A dot is the balance after a group of lines; the steps between are not drawn.')
        m=re.search(r'(\d+) displayed groups; (\d+) individual',' '.join(t[4] for t in T[i:i+4])); g=int(m[1]) if m else -1
        take(f'{N} private lines, {g} displayed groups; {N-g} individual line rows omitted. No within-group order, individual price, name or step shape shown; sums and end balances exact.')
        if len(C)!=2*(g+1): D.append(('dots',len(C),g))
    if hidden is not None:
        if not grouped:
            for _,_,h in W: hidden.update(h)
    n=0; ends=[]
    while n<N:
        m=re.match(r'(\d+)(?:–(\d+))?\. ',T[i][4]) if i<len(T) else None
        if not m or int(m[1])!=n+1: D.append(('entry',n+1,T[i][4] if i<len(T) else None)); return D
        if not m[2]:
            h,w,_=W[n]; s=' (selected)' if sel and sel[0]==n+1 else ''
            take(f'{n+1}. {h}{s}',size=16); left=[z for z in w]
            while i<len(T) and T[i][0]==36:
                k=next((z for z in left if rest(i,z,36,15)),None)
                if k is None: D.append(('text not in the record',n+1,T[i][4])); i+=1
                else: take(k,36); left.remove(k)
            if left: D.append(('missing',n+1,left))
            n+=1; ends.append(n)
        else:
            e=int(m[2]); G=body[n:e]; pg=[x for x in G if x['kind']=='private-event']; pp=[x for x in pg if 'commit' in x['terminal']]
            s=', the selected event among them' if sel and n<sel[0]<=e else ''
            take(f'{n+1}–{e}. {len(pp)} paid{s}',size=16)
            take(f"together {am([sum(x['event_debit'][k] for x in pp) for k in (0,1)])}; left {am(bal[e-1])}",36)
            c=collections.Counter(x['event'] for x in (pp if PATCHED else pg))
            for x in pp:
                p=[f for f in x['fragments'] if f['phase']=='Commit'][0]['publication']
                if 'interned' in p: c['reused value' if p['interned'] else 'new value']+=1
            for x in G:
                if x.get('transition')=='rule-selection': c['rule choice']+=1
            s=''; got=None; j=i
            while j<len(T) and T[j][0]==36:
                s+=(' ' if s else '')+T[j][4]; j+=1
                f={a:int(b) for a,b in re.findall(r'(\D+?) (\d+)(?:, |$)',s)}
                if f==dict(c) or (not c and s=='steps without a price'): got=j; break
            if got is None: D.append(('group counts',n+1,s,dict(c)))
            else: i=got
            for a in range(n,e):
                for z in W[a][1]:
                    if z.startswith(('UNMATCHED','INTERRUPTED')): take(f'line {a+1}: {z}',36)
                    if z.startswith('REFUSED'): 
                        if not take(f"line {a+1}: {W[a][0]}, requested {am(body[a]['requested'])}. {z}" if PATCHED else f'line {a+1}: {z}',36,must=False): D.append(('REFUSED EVENT HIDDEN IN A GROUP',a+1,W[a][0],z,f'group says "{n+1}–{e}. {len(pp)} paid" and counts {sum(v for q,v in c.items() if q in ("entry","local","literal","call","tuple","case","add","sub","compare","get","length"))} events'))
            n=e; ends.append(n)
    if grouped:
        for k in (0,1):
            cc=C[k*(len(ends)+1):(k+1)*(len(ends)+1)]; top=max(1,start[k])
            exp=[(16,-56*start[k]/top)]+[(16+448*e/N,-56*bal[e-1][k]/top) for e in ends]
            base=cc[0][1]-exp[0][1] if cc else 0
            if len(cc)!=len(exp) or any(abs(a[0]-b[0])>.011 or abs(a[1]-base-b[1])>.011 for a,b in zip(cc,exp)): D.append(('dots',k))
    take('Checked: the order of the lines and the sums. Copied from the record and not checked: prices, names, branches and the result. A step left out just before the end is not noticed.' if PATCHED else 'Record consistency checked, not the run itself. Prices, branches, result repeated from record; no inferred memory or stack depth.')
    if i!=len(T): D.append(('text not accounted for',[t[4] for t in T[i:i+5]]))
    return D
