"""Bounded, structural record visualizer, not a semantics checker."""
import argparse, json, html, sys, collections, xml.etree.ElementTree as ET
from pathlib import Path

def dump(x):
    return json.dumps(x,ensure_ascii=False,separators=(',',':'))
def require(b,msg):
    if not b: raise ValueError(msg)
def pair(p):
    require(isinstance(p,list) and len(p)==2 and all(type(x)==int and x>=0 for x in p),'invalid balance/debit')
    return p
def unique(pairs):
    d={}
    for k,v in pairs:
        require(k not in d,'duplicate member'); d[k]=v
    return d
def parse(raw,edition):
    require(edition=='E3','unsupported declared edition; expected E3')
    require(len(raw)<=64*1024**2,'byte limit reached')
    require(raw.endswith(b'\n'),'cut off: final LF absent')
    lines=raw.splitlines()
    require(1<len(lines)<=100001,'line limit or missing body')
    r=[json.loads(x,object_pairs_hook=unique,parse_constant=lambda x: (_ for _ in ()).throw(ValueError('nonfinite JSON'))) for x in lines]
    require(all(isinstance(x,dict) for x in r),'invalid line object')
    ident=tuple(r[0].get(k) for k in ('batch','start','observer'))
    require(ident[2] in ('ordinary','linked-exact'),'unsupported observer')
    require(all(tuple(x.get(k) for k in ('batch','start','observer'))==ident for x in r),'mixed run identity')
    require(all(x.get('edition','E3')=='E3' for x in r),'wrong explicit edition')
    require(r[-1].get('kind')=='public-projection','cut off: missing final projection')
    p=r[-1]['projection']; require(sum(k in p for k in ('result','stop','failure'))==1,'bad terminal projection')
    require((('available' in p) and ('selected_debit' in p)) if ident[2]=='linked-exact' else not ('available' in p or 'selected_debit' in p),'wrong observer projection')
    balance=initial=pair(r[0]['initial']); prefix=0; names=set(); rows=[]; stopped=False; samples=[]; stop=None; subjects=[]
    context=r[0]['start_context']; selection=context.get('selection')
    if 'grant' in context: require([context['grant']['W'],context['grant']['C']]==initial,'grant mismatch')
    for n,x in enumerate(r[:-1],1):
        require(x.get('start_context')==context,'changed context')
        kind=x['kind']; marks=[]; texts=[]
        if kind=='private-event':
            require(not stopped,'event after terminal stop')
            require(pair(x['initial'])==initial and pair(x['balances_before'])==balance,'balance discontinuity')
            require(x['committed_prefix_before']==prefix,'prefix discontinuity')
            debit=pair(x['event_debit']); after=pair(x['settled']); term=x['terminal']
            paid='commit' in term; require(after==[balance[i]-debit[i] for i in range(2)],'balance/debit mismatch')
            require(paid or debit==[0,0],'unpaid debit')
            prefix+=int(paid); require(x['committed_prefix_after']==prefix,'commit prefix mismatch')
            if 'committed_pair' in x: require(pair(x['committed_pair'])==[initial[i]-after[i] for i in range(2)],'cumulative debit mismatch')
            fragments=x['fragments']
            stages=[]
            for f in fragments:
                z=f.get('publication',{}) if f['phase']=='Commit' else f if f['phase']=='Stage' else {}
                zr=z.get('reference')
                if isinstance(zr,list) and len(zr)==2 and zr[0]=='formed':
                    require('interned' not in z,'legacy interned member unsupported in fresh-name subset')
                    if f['phase']=='Stage' and ('header' in z or 'digits' in z): stages.append(zr)
            commits=[f for f in fragments if f['phase']=='Commit']
            require(len(commits)==int(paid),'Commit fragment mismatch')
            if paid:
                c=commits[0]; require(c['paid_event']==term['commit'] and c['debit']==debit and c['paid_event']['commit_ordinal']==prefix,'Commit identity mismatch')
                pub=c.get('publication',{}); ref=pub.get('reference')
                if isinstance(ref,list) and len(ref)==2 and ref[0]=='formed':
                    k=ref[1]; require(type(k)==int and k>0,'invalid formed name')
                    if 'header' in pub or 'digits' in pub:
                        require(k==len(names)+1,'nonsequential or repeated formed name')
                        names.add(k); marks.append('value'); texts.append(f'formed value ID {k}')
                    else:
                        require(k in names,'unknown formed alias')
                require(all(z==ref for z in stages),'Stage/Commit formed reference mismatch')
                if x['event']=='entry' and 'activation' in pub: texts.append(f'entry activation {pub["activation"]}')
                if x['event']=='call' and 'activation' in pub:
                    marks.append('call'); texts.append(f'call {x["activation"]} → {pub["activation"]}')
                if selection==[x['definition'],x['occurrence'],x['visit']]: samples.append((debit,after,n))
            if 'stop' in term:
                stopped=True; stop=term['stop']; marks.append('stop'); texts.append('stop '+str(stop.get('axis',stop.get('cause','unspecified')))+'; requested '+dump(x.get('requested'))+'; deficits '+dump(x.get('deficits')))
            balance=after
            label=f'{x["event"]} {x["site"]} #{x["visit"]}'
        elif kind=='private-structure':
            require(pair(x['available'])==balance and x['committed_prefix']==prefix,'structure prefix or balance mismatch')
            label=x['transition']+' '+x['site']
            key=(x['site'],x.get('visit'),x.get('activation'))
            if x['transition']=='analysis-enter': subjects.append(key)
            if x['transition'] in ('analysis-select','analysis-subject-cut'):
                require(subjects and subjects.pop()==key,'unmatched analysis boundary')
            if x['transition']=='rule-selection':
                marks.append('rule')
                texts.append('rules '+dump([z['rule'] for z in x.get('rejected',[])])+' rejected; '+x['selection']+(' '+str(x['selected']['rule']) if 'selected' in x else ''))
                if 'callee_activation' in x: texts.append(f'caller {x["activation"]} → callee {x["callee_activation"]}')
            elif x['transition'] not in ('let-extension','analysis-enter','analysis-select','analysis-subject-cut'):
                raise ValueError('unsupported structural transition')
        else: raise ValueError('unexpected line kind')
        rows.append((n,balance,label,marks,texts))
    require(not subjects,'cut off: open analysis subject')
    require(('stop' in p)==stopped,'stop/projection mismatch')
    if stopped:
        require(all(stop.get(k)==v for k,v in p['stop'].items()),'wrong projected stop')
    if ident[2]=='linked-exact':
        require(len(samples)<=1,'ambiguous selected Commit')
        require((p['selected_debit'],p['available'])==(samples[0][:2] if samples else ([0,0],balance)),'sample mismatch')
    p=dict(p)
    if ident[2]=='linked-exact': p['_sample_line']=samples[0][2] if samples else None
    return rows,initial,p,ident

def draw(rows,initial,p,ident,mode,provenance):
    N=len(rows); width=1200; limit=40
    bsize=max(1,(N+limit-1)//limit)
    bins=[rows[i:i+bsize] for i in range(0,N,bsize)]
    height=440+min(40,len(bins))*34 if mode!='timeline' else 550
    a=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">', '<rect width="100%" height="100%" fill="white"/>', '<g font-family="sans-serif" font-size="15" fill="#152536">']
    def t(x,y,s,size=15):
        a.append(f'<text x="{x}" y="{y}" font-size="{size}">{html.escape(str(s))}</text>')
    def line(x1,y1,x2,y2,color):
        a.append(f'<path d="M{x1:.2f},{y1:.2f} L{x2:.2f},{y2:.2f}" stroke="{color}" stroke-width="2" fill="none"/>')
    t(20,28,f'{provenance} | declared E3 | {ident[2]} | {N} private lines',22)
    t(20,55,f'Start {ident[1]} • initial W/C {initial} • final settled W/C {rows[-1][1]}')
    term=next(k for k in ('result','stop','failure') if k in p)
    t(20,82,'END '+term+': '+dump(p[term]),17)
    if 'available' in p: t(20,105,'Selected sample (not necessarily final): debit '+dump(p['selected_debit'])+' available '+dump(p['available'])+(' from L'+str(p['_sample_line']) if p['_sample_line'] else ' (no selected Commit; final availability)'))
    # timeline uses separate normalized lanes; no interpolation: horizontal then vertical.
    if mode!='ledger':
        points=[(0,initial)]+[(g[-1][0],g[-1][1]) for g in bins]
        for i,color in enumerate(('#134fa0','#ad4300')):
            y=145+i*100; maxv=max(1,initial[i]); t(20,y+15,('W' if i==0 else 'C')+f' 0–{initial[i]}',15)
            if bsize>1: a.append(f'<circle cx="150" cy="{y+80-80*initial[i]/maxv:.2f}" r="4" fill="{color}"/>')
            for (n,b),(m,c) in zip(points,points[1:]):
                x1=150+1000*n/N;x2=150+1000*m/N
                y1=y+80-80*b[i]/maxv;y2=y+80-80*c[i]/maxv
                if bsize==1: line(x1,y1,x2,y1,color);line(x2,y1,x2,y2,color)
                else: # aggregated endpoints only: no fabricated intermediate curve
                    a.append(f'<circle cx="{x2:.2f}" cy="{y2:.2f}" r="4" fill="{color}"/>')
            t(150,y+97,'0'); t(1100,y+97,str(N))
        t(20,365,'Each point = last recorded balance of bin; no interpolated events.' if bsize>1 else 'Step = settled balance after each private record line.')
    if mode!='timeline':
        start=400 if mode=='hybrid' else 140
        for j,g in enumerate(bins):
            n,b,label,ms,ts=g[-1]; first=g[0][0]
            counts=collections.Counter(m for row in g for m in row[3])
            s=f'L{first}–{n} W/C {b} '+(label if len(g)==1 else str(len(g))+' lines')+' '+str(dict(counts))
            y=start+34*j
            t(20,y,s)
            detail='; '.join(txt for row in g for txt in row[4])
            if detail:
                a.append('<g><title>'+html.escape(detail)+'</title>')
                t(35,y+16,detail[:135]+('… (hover for exact details)' if len(detail)>135 else ''),12)
                a.append('</g>')
    else:
        counts=collections.Counter(m for row in rows for m in row[3])
        t(20,400,'Recorded marks: '+str(dict(counts)))
        for j,row in enumerate([r for r in rows if r[3]][:5]): t(20,425+18*j,f'L{row[0]} '+': '.join(row[4])[:135])
    t(20,height-18,'L = record line; # = occurrence visit; braces = mark counts. No inferred death, memory or call depth.',13)
    return '\n'.join(a+['</g></svg>'])+'\n'

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('record');ap.add_argument('--edition',required=True);ap.add_argument('--provenance',required=True,choices=['translated-capture','synthetic','external-unverified']);ap.add_argument('--mode',choices=['ledger','timeline','hybrid'],default='hybrid')
    args=ap.parse_args()
    try:
        with open(args.record,'rb') as f: raw=f.read(64*1024**2+1)
        svg=draw(*parse(raw,args.edition),args.mode,args.provenance)
        ET.fromstring(svg)
        print(svg,end='')
    except (ValueError,TypeError,KeyError,IndexError,OSError,RecursionError,MemoryError,ET.ParseError) as e:
        print('No picture: '+str(e));sys.exit(2)
