"""python3 -B replay.py REF SHARED DELIVERY : the 100 starts and their controls, both observers, against the author's rows; then planted faults."""
import sys,json,collections,copy
REF,SH,DEL=sys.argv[1:4]; sys.path.insert(0,SH); sys.dont_write_bytecode=True
import ref; from norm import *
load=lambda n:[json.loads(l) for l in open(DEL+'/'+n)]
D=load('STARTS.jsonl'); A={a['id']:a for a in load('ANSWERS.jsonl')}; K={a['id']:a for a in load('CONTROLS.jsonl')}
def terminal(doc,recs,a,cmpclose=True):
    s=summary(doc,recs); t=a['terminal']; e=[]
    def c(n,x,y):
        if x!=y: e.append((n,x,y))
    c('ending',s['ending'],t['kind']); c('paid',s['paid'],t['paid']); c('available',s['available'],t['available']); c('spent',s['spent'],t['committed_pair'])
    if t['kind']=='return': c('result',s['result'],t['result'] if isinstance(t['result'],int) else show(t['result']))
    if t['kind']=='failure': c('failure',s['failure'],{'held':t['held'],'payload':{'definition':t['definition'],'arguments':[x if isinstance(x,int) else show(x) for x in t['arguments']]}})
    if 'site' in t and t['kind']!='failure':
        c('place',s['place'],t['site'][:3])
        if t['kind']=='interrupt': [c(k,s[k],t[k]) for k in('after','cause','outstanding','released')]
        else: c('deficits',s['deficits'],t['deficits'])
        l=[r for r in recs if r['kind']=='private-event'][-1]
        # frames that are still open around the stopped event, outer to inner per kind, against the author's list without the stopped event's own
        cl=t['abstract_close'][::-1]; own=[x for x in cl if x[0]=='operands' and x[1:5]==t['site']]; rest=[x for x in cl if x[0]=='operands' and x[1:5]!=t['site']]
        mine=[['operands',f['definition'],f['occurrence'],len(f['completed'])] for f in l['pending_arguments']]+[['operands',f['definition'],f['occurrence'],len(f['completed'])] for f in l.get('pending_construction',[])]
        c('pending frames',sorted(mine),sorted([x[0],x[1],x[2],x[6]] for x in rest))
    return e
def show(v):
    if isinstance(v,int): return str(v)
    if v[0]=='tuple': return '⟨'+','.join(map(show,v[1]))+'⟩'
    return '%s.%d(%s)'%(v[1],v[2],show(v[3]))
def one(doc,a,rowsize=None):
    n=collections.Counter(); R={}
    for obs in('ordinary','linked-exact'):
        e,o,err=ref.run(REF,doc,obs); must(e==0,'exit %d %s'%(e,err)); R[obs]=ref.records(o)
    must(strip(R['ordinary'])==strip(R['linked-exact']),'observers differ in private records')
    return R
def compare(doc,a,R):
    diff=[]
    for obs in R:
        try: page(doc,R[obs],obs)
        except Bad as b: diff.append(('page',obs,str(b)))
    try: m=[fold(r) for r in rows(doc,R['linked-exact'])]
    except (Bad,KeyError) as b: return diff+[('rows',repr(b))]
    if 'linked' in a:
        for i,(x,y) in enumerate(zip(m,a['rows'])):
            for j in range(max(len(x),len(y))):
                if x[j:j+1]!=y[j:j+1]: diff.append(('row',i,j,x[0],x[j:j+1],y[j:j+1]))
        if len(m)!=len(a['rows']): diff.append(('row count',len(m),len(a['rows'])))
        if summary(doc,R['linked-exact'])['linked']!=a['linked']: diff.append(('linked',))
    elif len(m)!=a['rows']: diff.append(('row count',len(m),a['rows']))
    return diff+terminal(doc,R['linked-exact'],a)
if __name__=='__main__':
    tot=collections.Counter(); kinds=collections.Counter(); ends=collections.Counter(); keep={}; sig=collections.defaultdict(list)
    for d in D:
        u=copy.deepcopy(d); u['context']['schedule']='no-external-interruption'
        for name,doc,a in(('start',d,A[d['start']]),('control',u,K[d['start']])):
            R=one(doc,a); keep[d['start'],name]=(doc,a,R); x=compare(doc,a,R)
            for y in x: print('DIFF',d['start'],name,y)
            tot[name+(' differs' if x else ' agrees')]+=1; s=summary(doc,R['linked-exact']); ends[name,s['ending'],s.get('after')]+=1
            for r in rows(doc,R['linked-exact']): kinds[name,r[0],r[13] if r[0]=='event' else ('unreached' if r[7]=='unreached' else 'matched' if r[10] is not None else 'unmatched') if r[0]=='match' else '']+=1
            # behaviour: the whole normal form with every natural literal value blanked, prefixes and places kept
            if name=='start':
                b=lambda v: 'n' if isinstance(v,int) else [v[0],v[1],v[2],b(v[3])] if v[0]=='case' else [v[0],[b(z) for z in v[1]]]
                z=[r[:12]+[[b(v) for v in r[12]]]+r[13:] if r[0]=='event' else r[:8]+[[b(v) for v in r[8]],[[p,q,[[k,b(v)] for k,v in w]] for p,q,w in r[9]]]+r[10:] if r[0]=='match' else r for r in rows(doc,R['linked-exact'])]
                sig[json.dumps([d['program'],z],sort_keys=True)].append(d['start'])
    print(dict(tot)); [print(' ',k,v) for k,v in sorted(ends.items(),key=str)]; [print('  rows',k,v) for k,v in sorted(kinds.items(),key=str)]
    print('behaviours equal but for the size of one input natural:',len(sig)); [print('  ',' '.join(v)) for v in sig.values()]
    # planted faults, each must be seen
    print('PLANTS'); 
    def plant(label,start,ctl,f):
        doc,a,R=copy.deepcopy(keep[start,ctl]); f(doc,a,R); x=compare(doc,a,R); print('  %-62s %s'%(label,'SEEN '+str(x[0])[:110] if x else 'MISSED')); return bool(x)
    both=lambda g:lambda d,a,R:[g(R[o]) for o in R]; ok=[]
    idx=lambda rs,f:next(i for i,r in enumerate(rs) if f(r)); st=lambda r:'stop' in r.get('terminal',{})
    def setstop(k,v): return both(lambda rs:rs[idx(rs,st)]['terminal']['stop'].__setitem__(k,v))
    M=lambda r:r.get('transition')=='rule-selection'; C=lambda r:r.get('transition')=='analysis-subject-cut'
    ok+=[plant('cause changed','S001','start',setstop('cause','x')),
     plant('stop visit changed','S043','start',setstop('visit',1)),
     plant('committed prefix off by one','S045','start',setstop('committed_prefix',6)),
     plant('committed pair changed','S045','start',setstop('committed_pair',[6,0])),
     plant('outstanding at hold reported as zero','S002','start',setstop('outstanding_at_stop',[0,0])),
     plant('hold released twice','S056','start',both(lambda rs:rs[idx(rs,st)]['holds_released'].append([3,2]))),
     plant('subject cut dropped','S020','start',both(lambda rs:rs.pop(idx(rs,C)))),
     plant('unreached line added after a before-quote stop','S001','start',both(lambda rs:rs.insert(-1,{**{k:rs[-2][k] for k in('activation','definition','occurrence','visit','observer','start_context')},'kind':'private-structure','transition':'rule-selection','selection':'unreached','target':'f','ready_arguments':[],'committed_prefix':2,'available':rs[-2]['settled']}))),
     plant('unreached line dropped after a work refusal','C005','start',both(lambda rs:rs.pop(idx(rs,M)))),
     plant('rejected head dropped','S007','control',both(lambda rs:rs[idx(rs,M)]['rejected'].clear())),
     plant('chosen head changed (author side)','S045','start',lambda d,a,R:a['rows'][3].__setitem__(10,1)),
     plant('author row: visit','S043','start',lambda d,a,R:a['rows'][7].__setitem__(3,1)),
     plant('author row: activation','S045','start',lambda d,a,R:a['rows'][7].__setitem__(4,2)),
     plant('author row: producer ordinal','S014','start',lambda d,a,R:a['rows'][-1].__setitem__(11,[2])),
     plant('author row: value','S057','start',lambda d,a,R:a['rows'][-1].__setitem__(12,[2])),
     plant('author row: depth (jump counted as a call)','S045','start',lambda d,a,R:a['rows'][7].__setitem__(5,3)),
     plant('author pending frame count','S013','start',lambda d,a,R:a['terminal']['abstract_close'].__setitem__(1,['operands','main','use',1,1,'call',0])),
     plant('deficit changed','C013','start',lambda d,a,R:a['terminal'].__setitem__('deficits',[0,2])),
     plant('linked sample taken at the end','S045','start',lambda d,a,R:R['linked-exact'][-1]['projection'].__setitem__('available',[121,32])),
     plant('sample shown to the ordinary observer','S045','start',lambda d,a,R:R['ordinary'][-1]['projection'].__setitem__('available',[127,32])),
     plant('control result changed','S010','control',lambda d,a,R:a['terminal'].__setitem__('result',9)),
     plant('control row count changed','S010','control',lambda d,a,R:a.__setitem__('rows',a['rows']+1))]
    print('plants seen %d of %d'%(sum(ok),len(ok)))
