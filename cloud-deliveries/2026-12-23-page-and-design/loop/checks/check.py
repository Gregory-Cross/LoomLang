"""Independent mini-model of the loop text of 0432 (DEFINITION.md), against the delivered model.py.
Usage: python3 -I check.py FOLDER-WITH-model.py
Written as a machine with callbacks and a flat event log; shares no code with the delivery."""
import sys, random, importlib.util, json
sp=importlib.util.spec_from_file_location('theirs',sys.argv[1]+'/model.py');T=importlib.util.module_from_spec(sp);sp.loader.exec_module(T)
nat=lambda v:type(v) is int
B=lambda n:len(bin(n))-2
H=lambda v:B(v) if nat(v) else 1
class End(Exception):pass
def mine(d,fault=None):
    W,C=d['grant'];log=[];seen={};names=[0];stop=d.get('stop')
    def pay(site,w,c,new=False,ref=None,sized=False):
        nonlocal W,C
        seen[site]=k=seen.get(site,0)+1
        s=stop[2] if stop and stop[:2]==[site,k] else None
        def out(req,ph,why,name=None,r=None):
            log.append((site,k,req,ph,name,r,(W,C)))
            if why:raise End(why)
        if s=='before':out(None,'before','host-stop')
        if w>W:out((w,None if sized else c),'WorkCheck','work')
        if c>C:out((w,c),'ConstructionCheck','construction')
        if s=='hold':out((w,c),'hold','host-stop')
        W-=w;C-=c;name=None
        if new:names[0]+=1;name='F:%d'%names[0]
        r=name or ref;n=sum(e[3]=='commit' for e in log)+1
        out((w,c),'commit','host-stop' if s=='commit' else None,name,r)
        return r,n
    # a value is (content, name, payment number)
    def go(e,env):
        op,s=e[0],e[1]
        if op=='lit':return (e[2],)+pay(s,1,0,ref='L:'+s)
        if op=='local':v=env[e[2]];return (v[0],)+pay(s,1,0,ref=v[1])
        if op=='tuple':
            f=[go(x,env) for x in e[2]];return ([x[0] for x in f],)+pay(s,1+len(f)+sum(H(x[0]) for x in f),1+len(f),True)
        if op=='add':
            x=go(e[2],env)[0];y=go(e[3],env)[0]
            if not(nat(x) and nat(y)):return (None,)+pay(s,H(x)+H(y)+1,0,ref='none')
            a,b=B(x),B(y);m=max(a,b);return (x+y,)+pay(s,a+b+(m+1)+4*B(2*(a+b+2))+2*(m+1),B(x+y),True,sized=True)
        _,_,cnt,seed,body,mode=e
        n=go(cnt,env);y=go(seed,env) if seed else None
        if not nat(n[0]):return (None,'none',n[2])
        row=[]
        if mode=='row':rn,rp=pay(s+'#header',1,1,True)
        for i in range(n[0]):
            x=(i,)+pay(s+'#turn',1+B(i),B(i),True)
            v=go(body,{**env,s+'.x':x,**({s+'.y':y} if seed else {})})
            if mode=='row':
                _,rp=pay(s+'#append',(1 if fault=='append' else 1+H(v[0])),1,ref=rn);row.append(v[0])
            if seed:y=v
        return (row,rn,rp) if mode=='row' else y
    try:
        q=go(d['root'],{'x':(d['arg'],)+pay('@entry',1,0,ref='arg')});return 'return',log,q,names[0]+1
    except End as e:return e.args[0],log,None,names[0]+1
def norm(o):
    r=o['result']
    return (o['end'],[(e['site'],e['visit'],tuple(e['request']) if e['request'] else None,e['phase'],e['formed'],e['ref'],tuple(e['after'])) for e in o['events']],(r['v'],r['ref'],r['producer']) if r else None,o['next'])
R=random.Random(5)
def draw():
    c=[0]
    def S():c[0]+=1;return 'k%d'%c[0]
    def ex(d,sc):
        op=R.choice(['lit','local','local','tuple','add','for','for'] if d else ['lit','local'])
        s=S()
        if op=='lit':return ['lit',s,R.choice([0,1,2,3,9,[],None])]
        if op=='local':return ['local',s,R.choice(sc)]
        if op=='tuple':return ['tuple',s,[ex(d-1,sc) for _ in range(R.randrange(3))]]
        if op=='add':return ['add',s,ex(d-1,sc),ex(d-1,sc)]
        return loop(s,d,sc)
    def loop(s,d,sc):
        mode=R.choice(['row','last']);cnt=['lit',S(),R.choice([0,1,2,3,4,[]])] if R.random()<.8 else ['local',S(),R.choice([z for z in sc if z=='x' or z.endswith('.x')])]
        seed=ex(d-1,sc) if mode=='last' or R.random()<.4 else None
        return ['for',s,cnt,seed,ex(d-1,sc+[s+'.x']+([s+'.y'] if seed else [])),mode]
    s=S();d=dict(id='z',arg=R.choice([0,1,2,3,[]]),root=loop(s,R.choice([1,2,3]),['x']),grant=[R.choice([20,60,200,900]),R.choice([3,8,30,200])])
    if R.random()<.35:d['stop']=[s+R.choice(['#turn','#header','#append'] if d['root'][5]=='row' else ['#turn']),R.randrange(1,4),R.choice(['before','hold','commit'])]
    return d
docs=[draw() for _ in range(3000)]
ends={};ev=0;bad=0;fb=0
for d in docs:
    m=mine(d);t=norm(T.run(d));ends[t[0]]=ends.get(t[0],0)+1;ev+=len(m[1]);bad+=m!=t;fb+=mine(d,'append')!=t
print('random loops',len(docs),'events',ev,'ends',ends,'different',bad)
print('planted fault (append without the width of the entry): different',fb)
# small cases
L=lambda s,v:['lit',s,v];V=lambda s,b:['local',s,b]
def show(t,root,arg=0,grant=(900,900),**k):
    o=T.run(dict(id=t,arg=arg,root=root,grant=list(grant),**k));spent=[grant[0]-o['remaining'][0],grant[1]-o['remaining'][1]]
    print(t,'|',o['end'],'paid',spent,'value',o['result'] and (o['result']['v'],o['result']['ref'],'payment',o['result']['producer']),'next name',o['next']);return o
print('-- a row costs what the written tuple costs, plus its turns')
for n in range(4):
    a=show('row of %d sevens'%n,['for','l',L('n',n),None,L('b',7),'row']);b=show('written tuple of %d sevens'%n,['tuple','t',[L('b%d'%i,7) for i in range(n)]])
    turns=(sum(1+B(i) for i in range(n)),sum(B(i) for i in range(n)));cnt=1
    pa=[900-z for z in a['remaining']];pb=[900-z for z in b['remaining']]
    assert (pa[0]-turns[0]-cnt,pa[1]-turns[1])==tuple(pb)
print('-- whole before part in a row, part before whole in a written tuple')
o=show('row [0+1]',['for','l',L('n',1),None,['add','a',V('i','l.x'),L('o',1)],'row']);print('  names in order:',[(e['row'],e['formed']) for e in o['events'] if e['formed']])
o=show('tuple <0+1>',['tuple','t',[['add','a',L('z',0),L('o',1)]]]);print('  names in order:',[(e['row'],e['formed']) for e in o['events'] if e['formed']])
print('-- pay as you go loses the paid turns');show('2 turns, no room for the row',['for','l',V('n','x'),None,V('b','l.x'),'row'],2,(8,4))
print('-- count wrong, seed present');show('wrong count',['for','l',V('n','x'),L('s',7),V('b','l.x'),'row'],[])
print('-- last without start value');show('last, no seed, 1 turn',['for','l',V('n','x'),None,V('b','l.x'),'last'],1)
print('-- same with a seed that is never used');show('last, seed 0, 1 turn',['for','l',V('n','x'),L('s',0),V('b','l.x'),'last'],1)
print('-- entry that is a bare none: append names a payment, no origin')
o=show('row of one wrong loop',['for','l',L('n',1),None,['for','m',L('w',[]),None,L('b',0),'row'],'row']);print('  append data:',[e['data'] for e in o['events'] if e['row']=='row.append'])
