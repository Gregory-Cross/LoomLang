"""Run a start with a given allowance; stream the record through counters; nothing is stored.
usage: python3 -I run_records.py EVALUATOR START.json W C [observer=ordinary] [seconds=600] [input=JSON pool value] [plant=dropjump]
Prints result, last committed pair, events by kind, bytes, longest record, open activations.
Open activations: a call from activation a opens b at depth(a)+1; a self call in whole-result position
replaces a (E3-b), so depth(a). Checked in the record: a replaced activation has no later event.
plant=dropjump: treat no call as a jump (the peak must then grow)."""
import sys,json,subprocess,time,re,collections,threading
exe,src,W,C=sys.argv[1:5]
opt=dict(a.split('=',1) for a in sys.argv[5:])
obs=opt.get('observer','ordinary');cap=float(opt.get('seconds',600));plant=opt.get('plant')
d=json.load(open(src))
d['grant']={k:int(v) for k,v in (('W',W),('C',C)) if v!='-'}
if 'input' in opt:
    v=json.loads(opt['input'])
    if isinstance(v,str):d['admissions']={'H0':v}   # a label of the pool
    else:d['pool']['in']=v;d['admissions']={'H0':'in'}
defs=d['program']['definitions'];jump=set()
def tail(f,o):
    s=defs[f]['sites'][o]
    if s[0]=='call' and s[1]==f:jump.add(f+'.'+o)
    elif s[0]=='let':tail(f,s[2])
    elif s[0]=='case_of':
        for _,b in s[3]:tail(f,b)
        tail(f,s[4])
for f in defs:tail(f,defs[f]['root'])
raw=json.dumps(d,separators=(',',':')).encode()
p=subprocess.Popen([exe,d['batch']+'/'+d['start'],obs,'program-stdin',str(len(raw))],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
p.stdin.write(raw);p.stdin.close();t0=time.time()
timed=[False]
def kill():timed[0]=True;p.kill()
timer=threading.Timer(cap,kill);timer.start()
ev=collections.Counter();kinds=collections.Counter();size=big=0;depth={1:1};peak=1;replaced=set();bad=0;last=b'';lastpaid=b'';chain=None;chaindef={1:('main',None)}
ract=re.compile(rb'\{"activation":(\d+)');rnew=re.compile(rb'\{"activation":(\d+),"bindings"');rsite=re.compile(rb'"settled":\[\d+,\d+\],"site":"([^"]+)"');rdef=re.compile(rb'"definition":"([^"]+)","phase":"Stage"')
for l in p.stdout:
    size+=len(l);big=max(big,len(l));last=l
    i=l.find(b'"kind":"');k=l[i+8:l.index(b'"',i+8)]
    m=ract.match(l)
    if m:
        a=int(m[1])
        if a in replaced:bad+=1
    j=l.find(b'"event":"')
    if b'"kind":"private-event"' in l:
        # event name follows the definition member of the record itself
        j=l.find(b'"event":"',l.find(b'"deficits"'));e=l[j+9:l.index(b'"',j+9)].decode()
        paid=b'"phase":"Commit"' in l and b'"stop"' not in l[l.rfind(b'"terminal"'):]
        kinds['private-event']+=1
        if paid:ev[e]+=1;lastpaid=l
        if e=='call' and paid:
            b=int(rnew.search(l)[1]);s=rsite.search(l)[1].decode();g=rdef.search(l)[1].decode()
            j2=s in jump and plant!='dropjump'
            depth[b]=depth[a]+(not j2)
            if j2:replaced.add(a);chaindef[b]=(g,chaindef[a][1])
            else:chaindef[b]=(g,a)
            if depth[b]>peak:peak=depth[b];x=b;chain=[]
            if depth[b]==peak and chain==[]:
                x=b
                while x:chain.append(chaindef[x][0]);x=chaindef[x][1]
    else:kinds[k.decode()]+=1
timer.cancel();rc=p.wait();err=p.stderr.read()
sec=time.time()-t0
out={'start':d['start'],'observer':obs,'grant':d['grant'],'exit':rc,'capped':timed[0],'seconds':round(sec,1),'bytes':size,'longest':big,'rows':dict(kinds),'paid_events':sum(ev.values()),'by_event':dict(ev),'peak_open':peak,'chain':chain and chain[::-1],'activations':len(depth),'events_after_replacement':bad}
m=re.search(rb'"committed_pair":(\[\d+,\d+\])',lastpaid);out['committed_pair']=m and m[1].decode()
if not timed[0] and last:
    r=json.loads(last);r.pop('private_projection_accesses',None);r.pop('start_context',None);out['last']=r
print(json.dumps(out,ensure_ascii=False));print(err[:300].decode() if err else '',end='')
