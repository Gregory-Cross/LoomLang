"""python3 -B sweep.py REF SHARED DELIVERY OWNDIR : every program once without a stop, then a stop at every priced visit it reaches, at each point.
Laws: the lines before the stopped event are those of the run without a stop; the whole stream passes norm.page; before-quote always stops; hold and commit stop exactly when the event was paid, else the allowance stop is unchanged; a commit stop carries the same paid event."""
import sys,json,copy,collections
REF,SH,DEL,OWN=sys.argv[1:5]; sys.path.insert(0,SH); sys.dont_write_bytecode=True
import ref; from norm import *
docs=[json.loads(l) for l in open(DEL+'/STARTS.jsonl')]+[json.loads(l) for l in open(OWN+'/OWN-DOCS.jsonl')]
seen={}
for d in docs:
    k=json.dumps([d['program'],d['pool'],d['admissions'],d['grant'],d['selection']],sort_keys=True); seen.setdefault(k,d)
bare=lambda r:{k:strip(v) for k,v in r.items() if k not in('start_context','start')}
def runs(d):
    R={}
    for o in('ordinary','linked-exact'):
        e,b,err=ref.run(REF,d,o); must(e==0,'exit %d %s'%(e,err)); R[o]=ref.records(b); page(d,R[o],o)
    must(strip(R['ordinary'])==strip(R['linked-exact']),'observers'); return R['linked-exact']
cnt=collections.Counter(); bad=0
def law(d,base,i,after,alter=None):
    r=base[i]; t=[r['definition'],r['occurrence'],r['visit']]; x=copy.deepcopy(d); x['context']['schedule']={'selection':t,'after':after,'cause':'s'}
    s=runs(x); 
    if alter: alter(s)
    must([bare(a) for a in s[:i]]==[bare(a) for a in base[:i]],'prefix'); e=s[i]; st=e['terminal'].get('stop'); refused='axis' in r['terminal'].get('stop',{})
    if after=='before-quote': must(st and st.get('after')==after,'before-quote stops')
    elif refused: must([bare(a) for a in s]==[bare(a) for a in base],'the refusal stands'); return 'refusal stands'
    elif after=='hold': must(st and st.get('after')=='hold' and st['outstanding_at_stop']==r['requested'],'hold stops')
    else:
        a,b=bare(e),bare(r); a['terminal'].pop('stop',None); must(a==b and st,'same paid event')
    return after+' stops'
for d in seen.values():
    d=copy.deepcopy(d); d['context']['schedule']='no-external-interruption'
    try: base=runs(d)
    except Bad as x: print('BASE',d['start'],x); bad+=1; continue
    ruled=any('rules' in v for v in d['program']['definitions'].values()); cnt['programs with rules' if ruled else 'programs without rules']+=1
    for i,r in enumerate(base):
        if r['kind']!='private-event': continue
        for a in('before-quote','hold','commit'):
            try: cnt[r['event']+(' (ruled call)' if r['event']=='call' and 'rules' in d['program']['definitions'][r['source']['target']] else ''),law(d,base,i,a)]+=1
            except Bad as x: bad+=1; print('LAW',d['start'],r['site'],r['visit'],a,x)
print('programs, inputs and grants:',len(seen),'| stopped runs:',sum(v for k,v in cnt.items() if isinstance(k,tuple)),'(each under both observers) | against a law:',bad)
for k,v in sorted(cnt.items(),key=str): print(' ',k,v)
print('PLANTS'); d=copy.deepcopy(next(x for x in docs if x['start']=='S045')); d['context']['schedule']='no-external-interruption'; b=runs(d); n=0
def p(label,i,a,f):
    global n
    try: law(d,b,i,a,f); print('  MISSED',label)
    except Bad as x: n+=1; print('  SEEN  ',label,'->',x)
p('one earlier line changed',4,'hold',lambda s:s[1].__setitem__('settled',[0,0]))
p('hold reported as nothing outstanding',4,'hold',lambda s:s[4]['terminal']['stop'].__setitem__('outstanding_at_stop',[0,0]))
p('the paid event altered at commit',4,'commit',lambda s:s[4].__setitem__('event_debit',[0,0]))
p('stop dropped',4,'before-quote',lambda s:s[4]['terminal'].pop('stop'))
print('plants seen %d of 4'%n)
