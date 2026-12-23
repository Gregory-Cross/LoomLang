"""Own checker written from the page alone (stage 1). Lists EVERY document error and EVERY ground of a document.
Usage: python3 -I blindcheck.py FILE...   One JSON line per file."""
import sys,json
BUILT={'option':2,'order':3,'truth':2}
class R(Exception): pass
def reader(b):
    """returns value with objects as list of pairs wrapped; raises R(offset,pointer,why)"""
    n=len(b); i=0; depth=0
    def bad(o,p,w): raise R(o,p,w)
    def ws(i):
        while i<n and b[i] in b' \t\n\r': i+=1
        return i
    def esc(s): return s.replace('~','~0').replace('/','~1')
    def string(i,p):
        i+=1; st=i
        while True:
            if i>=n: bad(n,p,'end')
            c=b[i]
            if c==34: return b[st:i].decode(),i+1
            if c==92: bad(i,p,'escape')
            if c<32: bad(i,p,'control byte')
            if c<128: i+=1; continue
            if 0xc2<=c<=0xdf: k,lo,hi=1,0x80,0xbf
            elif c==0xe0: k,lo,hi=2,0xa0,0xbf
            elif c==0xed: k,lo,hi=2,0x80,0x9f
            elif 0xe1<=c<=0xef: k,lo,hi=2,0x80,0xbf
            elif c==0xf0: k,lo,hi=3,0x90,0xbf
            elif 0xf1<=c<=0xf3: k,lo,hi=3,0x80,0xbf
            elif c==0xf4: k,lo,hi=3,0x80,0x8f
            else: bad(i,p,'not UTF-8')
            for j in range(k):
                i+=1
                if i>=n: bad(n,p,'end')
                if not lo<=b[i]<=hi: bad(i,p,'not UTF-8')
                lo,hi=0x80,0xbf
            i+=1
    def value(i,p,d):
        i=ws(i)
        if i>=n: bad(n,p,'end')
        c=b[i]
        if c==34: return string(i,p)
        if 48<=c<=57:
            j=i+1
            if c==48:
                if j<n and 48<=b[j]<=57: bad(j,p,'leading zero')
                return 0,j
            while j<n and 48<=b[j]<=57: j+=1
            return int(b[i:j]),j
        if c in b'[{' and d==64: bad(i,p,'65 open containers')
        if c==91:
            global MAXD; MAXD=max(MAXD,d+1)
            out=[]; i=ws(i+1)
            if i<n and b[i]==93: return out,i+1
            while True:
                v,i=value(i,p+'/%d'%len(out),d+1); out.append(v); i=ws(i)
                if i>=n: bad(n,p+'/%d'%(len(out)-1),'end')
                if b[i]==93: return out,i+1
                if b[i]!=44: bad(i,p+'/%d'%(len(out)-1),'delimiter')
                i+=1
        if c==123:
            MAXD=max(MAXD,d+1)
            out={}; i=ws(i+1)
            if i<n and b[i]==125: return out,i+1
            while True:
                i=ws(i)
                if i>=n or b[i]!=34: bad(i,p,'name')
                k,i=string(i,p); q=p+'/'+esc(k)
                if k in out: bad(i-1,q,'repeated name')
                i=ws(i)
                if i>=n or b[i]!=58: bad(i,q,'colon')
                v,i=value(i+1,q,d+1); out[k]=v; i=ws(i)
                if i<n and b[i]==125: return out,i+1
                if i>=n or b[i]!=44: bad(i,q,'delimiter')
                i+=1
        if b[i:i+4]==b'null': return None,i+4
        bad(i,p,'value')
    v,i=value(0,'',0); i=ws(i)
    if i<n: bad(i,'','trailing input')
    return v
MAXD=0
isn=lambda v:isinstance(v,int) and not isinstance(v,bool)
iss=lambda v:isinstance(v,str)
def check(d,obs):
    E=[];G=[]
    err=lambda *a:E.append(' '.join(map(str,a)))
    def members(o,where,need,opt=()):
        if not isinstance(o,dict): err(where,'is no object'); return False
        for k in o:
            if k not in need and k not in opt: err(where,'has the member',k)
        for k in need:
            if k not in o: err(where,'lacks',k)
        return True
    members(d,'document',['batch','start','context','pool','admissions','offered','grant','declarations','program','selection','builtin_pool'])
    for k in ('batch','start'):
        if not iss(d.get(k)): err(k,'is no string')
    c=d['context']; members(c,'context',['admission','admission_map','build','descriptors','export','program','schedule','scope'])
    for k in ('admission','admission_map','build','export','program','scope'):
        if not iss(c.get(k)): err('context.'+k,'is no string')
    members(c['descriptors'],'descriptors',['canonical','hash','profile'])
    prof=c['descriptors'].get('profile')
    if prof not in('a3a-pair','a3b-pair'): err('profile',prof)
    if iss(c['export']) and c['export']!='b': err('export is',c['export'])
    if iss(c['scope']) and c['scope']!='serial-root': err('scope is',c['scope'])
    if 'grant' in d and members(d['grant'],'grant',[],['W','C']):
        for k in ('W','C'):
            if k in d['grant'] and not isn(d['grant'][k]): err('grant.'+k,'is no natural')
        if not('W' in d['grant'] and 'C' in d['grant']): G.append(('missing-required-grant',{'export':c['export']}))
    # pool
    P=d['pool']; val={}; badp=set()
    for k,v in P.items():
        if isn(v): continue
        if isinstance(v,list) and v and v[0]=='natural' and len(v)==3 and isn(v[1]) and iss(v[2]):
            w,s=v[1:]
            if w==0: err('pool',k,'has width zero'); badp.add(k)
            if len(s)!=w: err('pool',k,'length is not width'); badp.add(k)
            if set(s)-set('01'): err('pool',k,'has a digit that is not 0 or 1'); badp.add(k)
            if w>1 and s[-1:]!='1': err('pool',k,'high digit not one'); badp.add(k)
        elif isinstance(v,list) and v and v[0]=='tuple' and len(v)==2 and isinstance(v[1],list):
            for r in v[1]:
                if r not in P: err('pool',k,'names absent',r); badp.add(k)
        elif isinstance(v,list) and v and v[0]=='case' and len(v)==5:
            if v[4] not in P: err('pool',k,'names absent',v[4]); badp.add(k)
        else: err('pool',k,'malformed'); badp.add(k)
    kids=lambda k: [] if isn(P[k]) or P[k][0]=='natural' else (P[k][1] if P[k][0]=='tuple' else [P[k][4]])
    state={}
    def cyc(k):
        if k not in P: return False
        if state.get(k)==1: return True
        if state.get(k)==2: return False
        state[k]=1
        r=any([cyc(x) for x in kids(k)]); state[k]=2; return r
    cyclic=any([cyc(k) for k in list(P) if k not in badp])
    if cyclic: err('pool has a cycle')
    content={};ids={}
    def key(k):
        if k in ids: return ids[k]
        v=P[k]
        if isn(v): q=('n',v)
        elif v[0]=='natural': q=('n',sum((x=='1')<<i for i,x in enumerate(v[2])))
        elif v[0]=='tuple': q=('t',)+tuple(key(x) for x in v[1])
        else: q=('c',v[1],v[2],v[3],key(v[4]))
        ids[k]=content.setdefault(q,len(content)); return ids[k]
    if not cyclic and not badp:
        seen={}
        for k in P:
            q=key(k)
            if q in seen: err('pool',k,'and',seen[q],'hold one value')
            seen.setdefault(q,k)
    # declarations
    D=d['declarations']; pairs=list(D.items()) if isinstance(D,dict) else [tuple(x) for x in D]
    names=[a for a,_ in pairs]
    for a,n in pairs:
        if any(m in a for m in '.(),⟨⟩'): err('choice name',a,'has a mark')
        if not isn(n): err('count of',a)
    for i,a in enumerate(names):
        if a in BUILT: G.append(('built-in-choice-redeclared',{'declaration_position':i,'choice':a}))
        if a in names[:i]: G.append(('duplicate-choice-declaration',{'declaration_position':i,'choice':a}))
    def res(a):
        n=names.count(a)+(a in BUILT)
        return ('none',None) if n==0 else (('many',None) if n>1 else ('one',BUILT.get(a,dict(pairs).get(a))))
    # program
    pr=d['program']; members(pr,'program',['entry','definitions']); defs=pr['definitions']; lits=[]; edges={}
    e=pr['entry']
    if e not in defs: err('entry is no definition')
    for f,q in defs.items():
        ruled='rules' in q
        members(q,'definition '+f,['parameters','sites',('rules' if ruled else 'root')],())
        ps=q['parameters']; S=q['sites']
        if f=='' or '.' in f: err('definition key',repr(f))
        for s in S:
            if s in('','entry') or '.' in s: err('site key',f,repr(s))
        for i,p in enumerate(ps):
            if p in('','entry') or '.' in p: err('parameter',f,repr(p))
            if p in ps[:i]: err('parameter twice',f,p)
            if p in S: err('parameter',f,p,'has the name of a site')
        if f==e:
            if ruled: err('entry has rules')
            if len(ps)!=1: err('entry has',len(ps),'parameters')
        used={}
        def walk(s,sc,path):
            if s not in S: err('site',f+'.'+s,'absent'); return
            used[s]=used.get(s,0)+1
            if s in path: err('site loop',f,s); return
            if used[s]>1: err('site',f+'.'+s,'has two parents'); return
            n=S[s]; path=path+(s,); k=n[0]
            if k=='local' and len(n)==2:
                m=sc.count(n[1])
                if m!=1: err('local',f+'.'+s,'reads',n[1],'with',m,'binders in scope')
            elif k=='literal' and len(n)==2:
                if n[1] not in P: err('literal',f+'.'+s,'names absent',n[1])
                else: lits.append((f,s,n[1]))
            elif k=='let' and len(n)==3:
                walk(n[1],sc,path); walk(n[2],sc+[f+'.'+s],path)
            elif k=='call' and len(n)==3:
                if n[1] not in defs: err('call',f+'.'+s,'names absent',n[1])
                elif len(n[2])!=len(defs[n[1]]['parameters']): err('call',f+'.'+s,'has',len(n[2]),'arguments for',len(defs[n[1]]['parameters']))
                if not n[2]: err('nullary call',f,s)
                for x in n[2]: walk(x,sc,path)
            elif k=='tuple' and len(n)==2:
                for x in n[1]: walk(x,sc,path)
            elif k=='case' and len(n)==4:
                r,ct=res(n[1])
                if r=='none': G.append(('undeclared-choice',{'definition':f,'occurrence':s,'choice':n[1],'alternative':n[2]}))
                if r=='one' and n[2]>=ct: G.append(('case-number-out-of-range',{'definition':f,'occurrence':s,'choice':n[1],'alternative':n[2],'count':ct}))
                walk(n[3],sc,path)
            elif k=='case_of' and len(n)==5:
                walk(n[1],sc,path); r,ct=res(n[2]); L={'definition':f,'occurrence':s}
                if prof=='a3a-pair': G.append(('missing-operation-row',{**L,'operation':'analysis','profile':prof}))
                if r=='none': G.append(('undeclared-analysis-choice',{**L,'choice':n[2]}))
                seenj=[]
                for i,(j,b) in enumerate(n[3]):
                    X={**L,'choice':n[2],'position':i,'alternative':j}
                    if r=='one': X['count']=ct
                    if j in seenj: G.append(('duplicate-branch-number',X))
                    if r=='one' and j>=ct: G.append(('branch-number-out-of-range',X))
                    seenj.append(j); walk(b,sc+['%s.%s.b%d'%(f,s,i)],path)
                if n[4] is None:
                    if r=='one' and len({j for j in seenj if j<ct})<ct: G.append(('incomplete-case-coverage',L))
                else: walk(n[4],sc,path)
            elif k=='prim' and len(n)==3 and n[1] in('add','sub','compare') and len(n[2])==2:
                walk(n[2][0],sc,path)
                if n[2][1]!=n[2][0]: walk(n[2][1],sc,path)
            elif k=='length' and len(n)==2: walk(n[1],sc,path)
            elif k=='get' and len(n)==3: walk(n[1],sc,path); walk(n[2],sc,path)
            else: err('site',f+'.'+s,'has no form of the edition:',k)
        if ruled:
            if prof=='a3a-pair': G.append(('missing-operation-row',{'definition':f,'operation':'rule-selection','profile':prof}))
            if not q['rules']: G.append(('empty-rule-definition',{'definition':f}))
            for i,r in enumerate(q['rules']):
                members(r,'rule %s.%d'%(f,i),['patterns','body']); vs=[]
                def pat(p,pos,dep):
                    H={'definition':f,'rule':i,'parameter_position':pos,'payload_depth':dep}
                    if p[0]=='var' and len(p)==2:
                        if p[1]=='' or '.' in p[1]: err('variable name',f,i,repr(p[1]))
                        if p[1] in vs: G.append(('duplicate-pattern-variable',{**H,'variable':p[1]}))
                        else: vs.append(p[1])
                    elif p[0]=='con' and len(p)==4 and len(p[3])<=1:
                        r_,ct=res(p[1])
                        if r_=='none': G.append(('undeclared-pattern-choice',{**H,'choice':p[1]}))
                        if r_=='one' and p[2]>=ct: G.append(('pattern-alternative-out-of-range',{**H,'choice':p[1],'alternative':p[2],'count':ct}))
                        for x in p[3]: pat(x,pos,dep+1)
                    else: err('pattern',f,i,pos)
                for a,p in enumerate(r['patterns']): pat(p,a+1,0)
                if len(r['patterns'])!=len(ps): G.append(('rule-head-arity',{'definition':f,'rule':i,'expected':len(ps),'observed':len(r['patterns'])}))
                walk(r['body'],['%s.r%d.%s'%(f,i,v) for v in vs],())
        else: walk(q['root'],[f+'.'+p for p in ps],())
        for s in S:
            if s not in used: err('site',f+'.'+s,'lies on no path')
    # selections
    def look(sel):
        if sel[0] not in defs: return 'unknown'
        if sel[1]=='entry': return 'priced' if sel[0]==e else 'structural'
        S=defs[sel[0]]['sites']
        if sel[1] not in S: return 'unknown'
        return 'structural' if S[sel[1]][0] in('let','case_of') else 'priced'
    sel=d['selection']
    okt=lambda s:isinstance(s,list) and len(s)==3 and iss(s[0]) and iss(s[1]) and isn(s[2])
    if not okt(sel): err('selection malformed')
    elif obs=='linked-exact':
        if sel[2]==0: G.append(('visit-zero',{'selection':sel}))
        w=look(sel)
        if w!='priced': G.append(({'unknown':'unknown-occurrence','structural':'structural-selection'}[w],{'selection':sel}))
    sc=c['schedule']
    if sc!='no-external-interruption':
        if members(sc,'schedule',['selection','after','cause']):
            if 'cause' in sc and not iss(sc['cause']): err('schedule cause')
            if sc.get('after') not in('before-quote','hold','commit'): err('schedule phase')
            if not okt(sc.get('selection')): err('schedule selection')
            else:
                if sc['selection'][2]==0: err('schedule visit zero')
                if look(sc['selection'])!='priced': err('schedule target',sc['selection'],'is',look(sc['selection']))
    # handles, roots
    if len(d['offered'])!=1: err('offered')
    for h,r in d['admissions'].items():
        if r not in P: err('admission dangling')
    bp=d.get('builtin_pool',[])
    for r in bp:
        if r not in P: err('builtin_pool names absent')
    walks={}
    if not cyclic and not badp:
        size={}
        def sz(k):
            if k not in size: size[k]=1+sum(sz(x) for x in kids(k))
            return size[k]
        roots=[]
        for h in d['offered']:
            if h in d['admissions']: roots.append(('input',{'handle':h},d['admissions'][h]))
            else: G.append(('unadmitted-handle',{}))
        roots+=[('literal',{'definition':a,'occurrence':b,'site':a+'.'+b},r) for a,b,r in lits]
        t=sum(sz(r) for _,_,r in roots if r in P); walks['offered+literal']=t
        if t>100000: err('offered and literal walk',t,'visits')
        def own(k):
            v=P[k]; o=[]
            if not isn(v) and v[0]=='case':
                r,ct=res(v[1])
                if r=='none' or(r=='one' and ct!=v[2]): o.append('choice-descriptor-outside-program')
                if v[3]>=v[2]: o.append('root-case-number-out-of-range')
            return o
        cnt={}
        def ng(k):
            if k not in cnt: cnt[k]=len(own(k))+sum(ng(x) for x in kids(k))
            return cnt[k]
        t2=sum(ng(r) for r in bp); walks['reserved grounds']=t2
        fresh=set()
        def fr(k):
            if k not in fresh: fresh.add(k); [fr(x) for x in kids(k)]
        [fr(r) for r in bp]; walks['reserved labels']=len(fresh)
        if t2>100000: err('reserved grounds',t2)
        def paths(k,p):
            p=p+[k]
            for o in own(k): yield k,o,p
            for x in kids(k): yield from paths(x,p)
        if t<=100000 and t2<=1000:
            for kind,l,r in roots+[('builtin',{},r) for r in bp]:
                for k,o,p in paths(r,[]): 
                    v=P[k]; G.append((o,{'locus':kind,'reference':r,**l,'alternative':v[3],'catalogue_reference':k,'choice':v[1],'count':v[2],'path':p}))
    # B14
    b14=[]
    def live(f):
        q=defs[f]
        if 'root' in q: return [q['root']]
        out=[]
        for r in q['rules']:
            out.append(r['body'])
            if len(r['patterns'])==len(q['parameters']) and all(p[0]=='var' for p in r['patterns']): break
        return out
    if not E and not G:
        reach=[e]
        for f in reach:
            S=defs[f]['sites']
            def go(s,first=[0]):
                n=S[s];k=n[0]
                ch={'local':[], 'literal':[], 'let':n[1:3],'call':n[2] if k=='call' else 0,'tuple':n[1] if k=='tuple' else 0,'case':n[3:4],'case_of':0,'prim':n[2] if k=='prim' else 0,'length':n[1:2],'get':n[1:3]}[k]
                if k=='case_of': ch=[n[1]]+[b for _,b in n[3]]+([n[4]] if n[4] is not None else [])
                if k=='call' and n[1] not in reach: reach.append(n[1])
                if k in('prim','length','get'):
                    for a in ch:
                        x=a
                        while S[x][0]=='let': x=S[x][2]
                        if S[x][0]=='case_of': b14.append('%s.%s operand %s'%(f,s,a))
                for a in dict.fromkeys(ch): go(a)
            for r in live(f): go(r)
    return E,G,b14,walks
if __name__=='__main__':
    import os
    for f in sys.argv[1:]:
        b=open(f,'rb').read(); MAXD=0; o={'file':os.path.basename(f)}
        try: d=reader(b)
        except R as x: o['reader']=list(x.args); print(json.dumps(o,ensure_ascii=False)); continue
        o['depth']=MAXD
        for obs in('ordinary','linked-exact'):
            E,G,B,W=check(d,obs)
            o[obs]=dict(outcome='refused' if E or len(G)>1 or B else ('report' if G else 'run'),errors=E,grounds=G,B14=B,walks=W)
        if o['ordinary']==o['linked-exact']: o['both']=o.pop('ordinary'); o.pop('linked-exact')
        print(json.dumps(o,ensure_ascii=False))
