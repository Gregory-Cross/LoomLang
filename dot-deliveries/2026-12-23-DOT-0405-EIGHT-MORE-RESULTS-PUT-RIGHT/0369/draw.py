"""Draw one record of the reference evaluator (edition 3) as an SVG picture.

Checks selected line-order and balance relations, not completeness or correctness of a run. A missing final step, altered result, price, names, branches and some contradictory references can pass. The supplied provenance label is not verified.
"""
import argparse, json, html, sys, collections, unicodedata, xml.etree.ElementTree as ET

PROFILES=('a3a-pair','a3b-pair')
EVENTS=('entry','local','literal','call','tuple','case','add','sub','compare','get','length')

def dump(x):
    return json.dumps(x,ensure_ascii=False,separators=(',',':'))
def require(b,msg):
    if not b: raise ValueError(msg)
def pair(p):
    require(isinstance(p,list) and len(p)==2 and all(type(x)==int and x>=0 for x in p),'invalid balance/debit')
    return p
def optional_pair(p):
    require(isinstance(p,list) and len(p)==2 and all(x is None or type(x)==int and x>=0 for x in p),'invalid requested/deficit pair')
    return p
def formation(p):
    return any(k in p for k in ('header','binary_digits','digits','natural','width','slots','interned'))
def unique(pairs):
    d={}
    for k,v in pairs:
        require(k not in d,'duplicate member'); d[k]=v
    return d
def parse(raw,edition,names_mode="current"):
    require(edition=='E3','unsupported declared edition; expected E3')
    require(names_mode in ('current','fresh-candidate'),'unknown naming contract')
    require(len(raw)<=64*1024**2,'byte limit reached')
    require(raw.endswith(b'\n'),'cut off: final LF absent')
    lines=raw.splitlines()
    require(1<=len(lines)<=100001,'line limit or empty record')
    r=[json.loads(x,object_pairs_hook=unique,parse_constant=lambda x: (_ for _ in ()).throw(ValueError('nonfinite JSON'))) for x in lines]
    require(all(isinstance(x,dict) for x in r),'invalid line object')
    ident=tuple(r[0].get(k) for k in ('batch','start','observer'))
    require(ident[2] in ('ordinary','linked-exact'),'unsupported observer')
    require(all(tuple(x.get(k) for k in ('batch','start','observer'))==ident for x in r),'mixed run identity')
    require(all(x.get('edition','E3')=='E3' for x in r),'wrong explicit edition')
    if len(r)==1 and r[0].get('kind')=='pre-entry':
        report=r[0]['report']; require(isinstance(report,dict) and report,'invalid pre-entry report')
        return [],None,{'report':report},ident+(None,names_mode)
    require(r[-1].get('kind')=='public-projection','cut off: missing final projection')
    require(len(r)>1,'missing body')
    p=r[-1]['projection']; require(sum(k in p for k in ('result','stop','failure'))==1,'bad terminal projection')
    require((('available' in p) and ('selected_debit' in p)) if ident[2]=='linked-exact' else not ('available' in p or 'selected_debit' in p),'wrong observer projection')
    balance=initial=pair(r[0]['initial']); prefix=0; names=set(); rows=[]; stopped=False; samples=[]; stop=None; subjects=[]
    context=r[0]['start_context']; selection=context.get('selection')
    profile=context['descriptors']['profile']; require(profile in PROFILES,f'profile {profile} is not one of edition 3')
    ruled=context.get('meaning_manifest',{}).get('head_coverage',{}); visits=collections.Counter(); due=None; unmatched=None; opened=0
    if 'grant' in context: require([context['grant']['W'],context['grant']['C']]==initial,'grant mismatch')
    for n,x in enumerate(r[:-1],1):
        require(x.get('start_context')==context,'changed context')
        kind=x['kind']; marks=[]; texts=[]; price=None
        require(unmatched is None,'line after an unmatched call')
        require(due is None or (kind=='private-structure' and x['transition']=='rule-selection' and due[:3]==(x['site'],x['visit'],prefix)),'missing rule selection'); called=due; due=None
        if kind=='private-event':
            require(not stopped,'event after terminal stop')
            require(x['event'] in EVENTS,'unknown event '+str(x['event']))
            require(pair(x['initial'])==initial and pair(x['balances_before'])==balance,'balance discontinuity')
            require(x['committed_prefix_before']==prefix,'prefix discontinuity')
            debit=pair(x['event_debit']); after=pair(x['settled']); term=x['terminal']
            require(isinstance(term,dict) and set(term) in ({'commit'},{'stop'},{'commit','stop'}),'invalid terminal kinds')
            paid='commit' in term; early=term.get('stop',{}).get('after')=='before-quote'
            if early: require(not paid and x['requested'] is None and x['deficits'] is None and x['fragments']==[],'price before the quote'); price=None
            else:
                price=optional_pair(x['requested']); optional_pair(x['deficits']);require(price[0] is not None and x['deficits'][0] is not None,'missing exact work quote or deficit')
            require(not paid or debit[0]>0,'zero paid work')
            require(not paid or x['deficits']==[0,0] or 'stop' in term,'paid event has deficits')
            visit_key=(x['definition'],x['occurrence']); visits[visit_key]+=1; require(type(x['visit']) is int and x['visit']==visits[visit_key],'visit out of order')
            for z in term.values():
                require(all(z[k]==x[k] for k in ('definition','occurrence','site','visit')),'event and its terminal disagree')
            require(not paid or price==debit,'price and debit disagree')
            require(all(q in (None,z) for f in x['fragments'] if f['phase']=='Quote' for q,z in zip(optional_pair(f['requested']),price)),'price and quote disagree')
            require(x['event']=='entry' or all(z.get('activation',x['activation'])==x['activation'] for z in term.values()),'event and its terminal disagree')
            require(after==[balance[i]-debit[i] for i in range(2)],'balance/debit mismatch')
            require(paid or debit==[0,0],'unpaid debit')
            prefix+=int(paid); require(x['committed_prefix_after']==prefix,'commit prefix mismatch')
            if 'committed_pair' in x: require(pair(x['committed_pair'])==[initial[i]-after[i] for i in range(2)],'cumulative debit mismatch')
            fragments=x['fragments']
            stages=[]; formed_stages=[]
            for f in fragments:
                z=f.get('publication',{}) if f['phase']=='Commit' else f if f['phase']=='Stage' else {}
                zr=z.get('reference')
                if f['phase'] in ('Stage','Commit') and formation(z):
                    require(x['event'] in ('tuple','case','add','sub','compare','length'),'formation on nonforming event')
                    if names_mode=='current': require(type(z.get('interned')) is bool,'current formation needs boolean interned')
                    else: require('interned' not in z,'fresh candidate has no interned flag')
                    if f['phase']=='Stage': formed_stages.append({k:v for k,v in z.items() if k!='phase'})
                if isinstance(zr,list) and len(zr)==2 and zr[0]=='formed':
                    if f['phase']=='Stage' and formation(z): stages.append(zr)
            commits=[f for f in fragments if f['phase']=='Commit']
            require(len(commits)==int(paid),'Commit fragment mismatch')
            if paid:
                c=commits[0]; require(c['paid_event']==term['commit'] and c['debit']==debit and c['paid_event']['commit_ordinal']==prefix,'Commit identity mismatch')
                pub=c.get('publication',{}); ref=pub.get('reference')
                is_form=formation(pub)
                require(not is_form or formed_stages==[pub],'Stage/Commit formation mismatch')
                new_form=is_form and (names_mode=='fresh-candidate' or pub.get('interned') is False)
                formed_ref=isinstance(ref,list) and len(ref)==2 and ref[0]=='formed'
                require(not new_form or formed_ref,'new formation needs fresh ordinal')
                if formed_ref:
                    k=ref[1]; require(type(k)==int and k>0,'invalid formed name')
                    if new_form:
                        require(k==len(names)+1,'nonsequential or repeated formed name')
                        names.add(k); marks.append('new value'); texts.append(f'forms new value, name {k}')
                    else:
                        require(k in names,'unknown formed alias')
                if is_form and not new_form:
                    marks.append('reused value'); texts.append('forms paid result using existing name '+(str(ref[1]) if formed_ref else dump(ref)))
                if not is_form and x['event'] in ('add','sub','compare','length'): texts.append('gives existing reference '+reference(ref))
                if is_form and pub.get('header',{}).get('kind')=='case': texts.append(f'the value is {pub["header"]["choice"]}.{pub["header"]["alternative"]}')
                if is_form and 'natural' in pub: texts.append('recorded natural '+str(pub['natural']))
                if 'slots' in pub: texts.append('ordered slots: '+', '.join(reference(v) for v in pub['slots']))
                if x['event'] in ('local','literal','get') and ref is not None: texts.append('selects existing reference '+reference(ref))
                if x['event']=='entry': texts.append('input reference '+reference(x['source'].get('reference')))
                if x['event'] in ('add','sub','compare','get','length') and 'operands' in x['source']: texts.append('operand references: '+', '.join(reference(v['reference']) for v in x['source']['operands']))
                require(all(z==ref for z in stages),'Stage/Commit formed reference mismatch')
                if 'activation' in pub: opened+=1; require(pub['activation']==opened,'activation out of order')
                if x['event']=='entry' and 'activation' in pub: texts.append(f'opens invocation (activation) {pub["activation"]}')
                if x['event']=='call' and 'activation' in pub:
                    marks.append('call'); texts.append(f'activation {x["activation"]} calls {pub["activation"]}')
                    if x['source']['target']==x['definition']: texts.append('self-call; tail position not shown in record')
                    if x['source']['target'] in ruled and 'stop' not in term: due=(x['site'],x['visit'],prefix,'paid')
                if selection==[x['definition'],x['occurrence'],x['visit']]: samples.append((debit,after,n))
            if 'stop' in term:
                stopped=True; stop=term['stop']; marks.append('stop')
                if 'axis' in stop:
                    short=x['deficits']
                    require(not paid and all((d in (None,0) if q is None else d==max(0,q-b)) for d,q,b in zip(short,price,balance)) and any(short),'deficits do not fit price and balance')
                    require(stop['axis']==('work' if short[0] else 'construction'),'stop axis does not fit the deficits')
                    if short[0]:marks.append('short-work')
                    if short[1]:marks.append('short-construction')
                    texts.append(f'REFUSED: {stop["axis"]} is short by {short[0] or short[1]}'+(f', construction by {short[1]}' if short[0] and short[1] else '')+('; construction shortage unknown' if short[1] is None else ''))
                else: texts.append('INTERRUPTED'+(' after payment' if paid else ', not paid')+': '+str(stop['cause']))
            if x['event']=='call':
                target=x.get('source',{}).get('target')
                if target is not None:texts.append('calls definition '+dump(target))
                if not paid and target in ruled and 'axis'in term.get('stop',{}):due=(x['site'],x['visit'],prefix,'unpaid')
            balance=after
            label=f'{x["event"]} {dump(x["site"])}'+(f', visit {x["visit"]}' if x['visit']>1 else '')
        elif kind=='private-structure':
            require(pair(x['available'])==balance and x['committed_prefix']==prefix,'structure prefix or balance mismatch')
            label={'let-extension':'let','analysis-enter':'case analysis begins','analysis-select':'case analysis chooses','analysis-subject-cut':'case analysis cut','rule-selection':'rules of '+dump(x.get('target'))}.get(x['transition'],'?')+', '+dump(x['site'])+(f', visit {x["visit"]}' if 'visit'in x else '')
            key=(x['site'],x.get('visit'),x.get('activation'))
            if x['transition']=='analysis-enter': subjects.append(key)
            if x['transition'] in ('analysis-select','analysis-subject-cut'):
                require(subjects and subjects.pop()==key,'unmatched analysis boundary')
            if x['transition']=='let-extension':
                for name in ('binding','binder','reference','value','initializer_reference','bound_at_prefix'):
                    if name in x:texts.append(name+': '+dump(x[name]))
            if x['transition']=='analysis-select':
                h=x['subject_header']; body=x['selection'].get('body')
                texts.append('on '+(f'{dump(h["choice"])}.{h["alternative"]}' if h['kind']=='case' else 'a '+str(h['kind']))+': '+(('else: ' if x['selection'].get('kind')=='else' else '')+'goes to '+dump(body['site']) if body else 'no branch, returns none'))
            if x['transition']=='rule-selection':
                require(called is not None and (x['selection']=='unreached')==(called[3]=='unpaid'),'rule selection without its unique call')
                marks.append('rule choice')
                tried=[z['rule'] for z in x.get('rejected',[])]
                require(tried==list(range(len(tried))) and x.get('selected',{'rule':len(tried)})['rule']==len(tried),'rules tried out of order')
                require(x.get('callee_activation',opened)==opened,'wrong called activation')
                if tried: texts.append('no fit: rule '+', '.join(map(str,tried)))
                texts.append({'matched':'fits: rule '+str(x.get('selected',{}).get('rule')),'unmatched':'UNMATCHED: no rule fits','unreached':'unreached: the call was not paid'}[x['selection']])
                if x['selection']=='unmatched': unmatched=x['failure']
            elif x['transition'] not in ('let-extension','analysis-enter','analysis-select','analysis-subject-cut'):
                raise ValueError('unsupported structural transition')
        else: raise ValueError('unexpected line kind')
        rows.append((n,balance,label,marks,texts,price if kind=='private-event' else False,kind=='private-event' and paid))
    require(due is None,'missing rule selection')
    require(not subjects or 'failure' in p,'cut off: open analysis subject')
    require(('failure' in p)==(unmatched is not None),'failure without its unmatched call')
    if unmatched: require(p['failure']['payload']['definition']==unmatched['definition'],'wrong projected failure')
    require(('stop' in p)==stopped,'stop/projection mismatch')
    if stopped:
        require(all(stop.get(k)==v for k,v in p['stop'].items()),'wrong projected stop')
    if ident[2]=='linked-exact':
        require(len(samples)<=1,'ambiguous selected Commit')
        require((p['selected_debit'],p['available'])==(samples[0][:2] if samples else ([0,0],balance)),'sample mismatch')
    p=dict(p)
    if ident[2]=='linked-exact': p['_sample_line']=samples[0][2] if samples else None
    return rows,initial,p,ident+(profile,names_mode)

def show(x):
    """Text as it can be read: invisible, blank and direction-turning characters are written out."""
    return ''.join(c if c==' ' or unicodedata.category(c)[0] not in 'CZ' else f'\\u{{{ord(c):x}}}' for c in str(x))
def advance(c):
    if c.isascii() or c in '–→×…⟨⟩': return .61
    return 0 if unicodedata.category(c)=='Mn' else 1.05
def wrap(s,room,cap):
    """Lines of at most `room` em. Text beyond `cap` lines is counted, never dropped silently."""
    out=[]; s=show(s); i=0
    while i<len(s):
        if len(out)==cap: out.append(f'… {len(s)-i} more characters in the record'); break
        used=0; j=i
        while j<len(s) and used+advance(s[j])<=room: used+=advance(s[j]); j+=1
        if j<len(s):
            k=s.rfind(' ',i+1,j)
            if k>i+(j-i)//2: j=k+1
        out.append(s[i:j].rstrip(' ') or ' '); i=j
    return out or ['']
def reference(r):
    return 'value '+str(r[1]) if isinstance(r,list) and len(r)==2 and r[0]=='formed' else dump(r)
def amounts(p): return ', '.join('–' if v is None else str(v) for v in p)

# 480 units wide: shown 375 px wide, the 16 and 15 unit letters are 12.5 and 11.7 px high.
WIDTH=480; LEFT=16; INK='#152536'; COLOR=('#222222','#555555'); ALARM='#111111'
def draw(rows,initial,p,ident,mode,provenance):
    a=[]; y=10
    def path(d,color,w=2): a.append(f'<path d="{d}" stroke="{color}" stroke-width="{w}" fill="none"/>')
    def t(s,size=16,x=LEFT,cap=4,bold=False,color=INK):
        nonlocal y
        for l in wrap(s,(WIDTH-LEFT-x)/size,cap):
            y+=round(size*1.35)
            a.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" xml:space="preserve" direction="ltr" unicode-bidi="bidi-override"'+(' font-weight="bold"' if bold else '')+f'>{html.escape(l)}</text>')
    batch,name,observer,profile,names_mode=ident
    require(names_mode!='fresh-candidate' or provenance=='synthetic','fresh-name candidate requires synthetic label')
    t('Run '+dump(name)+'; batch '+dump(batch),20,bold=True)
    t(f'Caller-supplied label (not verified): {provenance}; '+('E3 current naming' if names_mode=='current' else 'future fresh-name candidate (not an E3 runtime run)')+(f', {profile}' if profile else '')+f', {observer}',15)
    y+=8
    if 'report' in p:
        t('Refused before the start. No event, nothing paid.',bold=True,color=ALARM)
        for k,v in p['report'].items(): t(f'{k}: '+(v if isinstance(v,str) else dump(v)))
    else:
        if 'result' in p: t('Returned '+(p['result'] if isinstance(p['result'],str) else dump(p['result'])),bold=True,cap=8)
        elif 'failure' in p:
            f=p['failure']; t('Failed: no rule of '+f['payload']['definition']+' fits ('+', '.join(v if isinstance(v,str) else dump(v) for v in f['payload']['arguments'])+')',bold=True,color=ALARM,cap=8)
            if f.get('held'): t('held: '+dump(f['held']))
        else: t('Stopped: '+('not enough '+p['stop']['axis'] if 'axis' in p['stop'] else 'interrupted, '+str(p['stop'].get('cause'))),bold=True,color=ALARM)
        t('Pairs: work, construction. Paid = consumed; left = remaining. Dash = unknown.',15,cap=5)
        t(f'Allowed {amounts(initial)}; left at the end {amounts(rows[-1][1])}',cap=9)
        t('Total paid '+amounts([initial[i]-rows[-1][1][i] for i in (0,1)])+'; '+str(sum(r[6] for r in rows))+' paid events.',15,cap=9)
        if 'available' in p:
            t('The observer asks to highlight one event; this is an intermediate sample, not a second execution.',15,cap=6)
            t(f'Selected event on line {p["_sample_line"]}: paid {amounts(p["selected_debit"])}, then left {amounts(p["available"])}' if p['_sample_line'] else 'The selected event was not paid.',cap=9)
        N=len(rows);limit=40
        terminal=[i for i,r in enumerate(rows) if 'stop'in r[3]or any(z.startswith('UNMATCHED')for z in r[4])]
        require(len(terminal)<=1,'multiple terminal events')
        bsize=max(1,(N+37)//38)if N>limit else 1
        def groups(v):return [v[i:i+bsize]for i in range(0,len(v),bsize)]
        if terminal:
            k=terminal[0];bins=groups(rows[:k])+[rows[k:k+1]]+groups(rows[k+1:])
        else:bins=groups(rows)
        require(len(bins)<=limit,'group display cap')
        if mode!='ledger':
            points=[(0,initial)]+[(g[-1][0],g[-1][1]) for g in bins]; x0,x1=LEFT,WIDTH-LEFT; h=56
            for i,color in enumerate(COLOR):
                y+=10; t(("Work","Construction")[i]+(f' left, from {initial[i]} (top) to 0 (bottom)' if initial[i] else ': none allowed'),15); y+=8
                path(f'M{x0},{y+h}H{x1}','#555555',1); top=max(1,initial[i])
                at=lambda n,b: (x0+(x1-x0)*n/N,y+h-h*b[i]/top)
                if bsize==1:
                    d='M%.2f,%.2f'%at(*points[0])
                    for n,b in points[1:]: d+='H%.2f V%.2f'%at(n,b)
                    path(d,color)
                else:
                    for q in points: a.append('<circle cx="%.2f" cy="%.2f" r="3" fill="%s"/>'%(*at(*q),color))
                for r in rows:
                    if ('short-work','short-construction')[i] in r[3]:
                        cx,cy=at(r[0],r[1]); cx-=6; path(f'M{cx-5:.2f},{cy-5:.2f}l10,10m0,-10l-10,10',ALARM,3)
                y+=h
                if N<=12:
                    for n in range(N+1):
                        xx=x0+(x1-x0)*n/N
                        path(f'M{xx:.2f},{y}v4','#555555',1)
                        a.append(f'<text x="{xx:.2f}" y="{y+15}" font-size="13" text-anchor="middle" fill="{INK}">{n}</text>')
                    y+=18
                t(f'End: {rows[-1][1][i]} '+('work' if i==0 else 'construction')+' left',15,cap=5)
            t('× = known positive shortage, no debit for that request. Chart approximate; numbers exact.',15,cap=6)
            t('Left to right: record lines 1 to '+str(N)+('. A dot is the balance after a group; hidden individual steps except the terminal stop/failure, always shown.' if bsize>1 else '.'),15)
        if bsize>1: t(f'{N} private lines, {len(bins)} displayed groups; {N-len(bins)} individual line rows omitted. Stop or failure shown separately; group sums and end balances exact.',15,cap=8)
        if mode!='timeline':
            y+=8
            for g in bins:
                y+=6; n,b,label,marks,texts,price,paid=g[-1]; alarm=any('stop' in r[3] or any(z.startswith('UNMATCHED') for z in r[4]) for r in g); y0=y
                sel=' (selected)' if any(r[0]==p.get('_sample_line') for r in g) else ''
                if len(g)==1:
                    t(f'{n}. {label}{sel}',bold=bool(marks),color=ALARM if alarm else INK)
                    if price is False: t(f'no price; left {amounts(b)}',15,36)
                    elif paid: t(f'paid {amounts(price)}; left {amounts(b)}',15,36)
                    else: t((f'NOT PAID; requested {amounts(price)}; ' if price is not None else 'NOT PAID; before quote, no price; ')+f'left {amounts(b)}',15,36)
                    for z in texts: t(z,15,36)
                else:
                    done=[r[5] for r in g if r[6]]; c=collections.Counter(r[2].split(' ')[0] for r in g if r[6]); m=collections.Counter(z for r in g for z in r[3] if z not in ('call','stop','short-work','short-construction'))
                    t(f'{g[0][0]}–{n}. {len(done)} paid'+(', the selected event among them' if sel else ''),bold=True)
                    t(f'together {amounts([sum(v[i] for v in done) for i in (0,1)])}; left {amounts(b)}',15,36)
                    t(', '.join(f'{k} {v}' for k,v in (c+m).items()) or 'steps without a price',15,36)
                    for r in g:
                        for z in r[4]:
                            if z.startswith(('UNMATCHED','INTERRUPTED','REFUSED')): t(f'line {r[0]}: '+(f'{r[2]}, requested {amounts(r[5])}. ' if z.startswith('REFUSED') else '')+z,15,36,color=ALARM)
                if alarm: path(f'M6,{y0+4}V{y+4}',ALARM,4)
        else:
            for k in terminal:
                n,b,label,marks,texts,price,paid=rows[k]
                t(f'{n}. {label}',bold=True,color=ALARM)
                t(('no price; ' if price is False else 'paid '+amounts(price)+'; ' if paid else 'NOT PAID; requested '+amounts(price)+'; ' if price is not None else 'NOT PAID; before quote, no price; ')+'left '+amounts(b),15,36)
                for z in texts:t(z,15,36)
            c=collections.Counter(m for r in rows for m in r[3]); y+=6
            t(f'{sum(r[6] for r in rows)} paid events'+(': ' if c else '')+', '.join(f'{k} {v}' for k,v in c.items()),15)
    y+=10; t('The report is repeated from the record, not checked.' if 'report' in p else 'Checked selected line order and balance sums, not the run or completeness. Prices, names, branches and result copied, not verified. A missing final step or contradictory reference can pass. Work is not time; construction is not live memory.',15,cap=8)
    y+=14
    return '\n'.join([f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{y}" viewBox="0 0 {WIDTH} {y}" role="img" font-family="ui-monospace, Menlo, Consolas, monospace">',f'<title>{html.escape(show(name))}</title>','<style>@media (max-device-width:600px){svg:root{width:100%;height:auto}}</style>','<rect width="100%" height="100%" fill="white"/>']+a+['</svg>'])+'\n'

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('record');ap.add_argument('--edition',required=True);ap.add_argument('--provenance',required=True,choices=['linux-capture','translated-capture','synthetic','external-unverified']);ap.add_argument('--names',choices=['current','fresh-candidate'],default='current');ap.add_argument('--mode',choices=['ledger','timeline','hybrid'],default='hybrid')
    args=ap.parse_args()
    try:
        with open(args.record,'rb') as f: raw=f.read(64*1024**2+1)
        svg=draw(*parse(raw,args.edition,args.names),args.mode,args.provenance)
        ET.fromstring(svg)
        sys.stdout.buffer.write(svg.encode())
    except (ValueError,TypeError,KeyError,AttributeError,IndexError,OSError,RecursionError,MemoryError,ET.ParseError) as e:
        print('No picture: '+show(str(e) or type(e).__name__),file=sys.stderr);sys.exit(2)
