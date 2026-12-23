"""Second adversary bank for the guards bank.py leaves silent: chains of subsets with ONE wrong step that hide a collision, and doubly-even rows
with odd overlap.  Writes work/bank2_p.txt, runs it on every guard-removed base program whose first bank gave no false claim."""
import json,subprocess,itertools,collections
from lib import *
from spec import *
def tab(H,n,q,t,Q):
    s=[syn(H,I) for I in Q]
    if len(set(s))<len(s):return None
    R=sorted(range(len(Q)),key=lambda i:s[i]);pos=[0]*len(Q)
    for a,i in enumerate(R):pos[i]=a
    return (tuple(vec(h,n) for h in H),q,t,tuple((I,s[i],pos[i]) for i,I in enumerate(Q)),tuple(R))
out={}
def add(o):out.setdefault(txt(o),o)
def reps(n,d):   # false codes: span of two rows holding a word of weight d and a lighter one, first word sorted
    x=(1<<d)-1
    for y in range(1,1<<n):
        if y!=x and mind([x,y])<d:yield [x,y] if pc(y)!=d or y>x else [y,x],d
for n,t in ((3,1),(4,1),(5,2),(6,2)):
    d=2*t+1;Q=[I for l in range(t+1) for I in itertools.combinations(range(n),l)]
    odd=[(0,)*2,(n,),(1,0)]+([I for I in itertools.combinations(range(n),t+1)][:6])
    for M,_ in reps(n,d):
        G=tuple(vec(g,n) for g in M);H=dual(M,n);wi=wit(M,n,d)
        L=[Q[j:] for j in range(len(Q)+1)]+[Q[:j] for j in range(len(Q))]
        for i in range(1,len(Q)):                       # after row i-1 jump to any row j>i (or back), then go on correctly
            for j in range(len(Q)):
                if j!=i:L.append(Q[:i]+Q[j:])
        for i in range(len(Q)):
            for I in odd:L.append(Q[:i]+[I]+Q[i+1:]);L.append(Q[:i]+[I]+Q[i:])
        for K in L:
            try:e=tab(H,n,1,t,list(K))
            except TypeError:continue
            except IndexError:continue
            if e:add((n,G,d,2,wi,e))
        ch=[Q[0]]                                      # keep every subset whose syndrome is new
        for I in Q[1:]:
            if syn(H,I) not in [syn(H,J) for J in ch]:ch.append(I)
        add((n,G,d,2,wi,tab(H,n,1,t,ch)))
for n in (5,6,7):
    for a,b in itertools.combinations([x for x in range(1<<n) if pc(x)==4],2):
        if pc(a&b)&1:
            M=[a,b];d=4
            for H in ((),dual(M,n)):add((n,tuple(vec(g,n) for g in M),d,2,wit(M,n,d),strong(list(H),n,4,0)))
ob=[out[k] for k in sorted(out,key=lambda k:(len(k),k))]
with open(B+'/bank2_p.txt','w') as f:
    for o in ob:s=spec(o);f.write('%s %s %s\n'%('-' if s is None else s,''.join('T' if truth(o,j) else 'F' for j in range(5)),txt(o)))
print('objects',len(ob),'real program against spec:',len(subprocess.run([B+'/runv',B+'/p.txt','0','3000000','b'],stdin=open(B+'/bank2_p.txt'),capture_output=True,text=True).stdout.splitlines()))
L=[l.rstrip('\n') for l in open(B+'/bank2_p.txt')]
with open(B+'/mutbank2.jsonl','w') as f:
    for g in json.load(open(B+'/guards.json')):
        if g['prog']!='p' or g['kind'].endswith('.2 arm'):continue
        r=subprocess.run([B+'/runv',g['file'],'0','3000000','b'],stdin=open(B+'/bank2_p.txt'),capture_output=True,text=True)
        bad=[(int(a)-1,int(b),t) for a,b,t in (l.split() for l in r.stdout.splitlines() if 'stop' not in l)];acc=[x for x in bad if x[1]>=0];fal=[x for x in acc if x[2]=='F']
        s=lambda x:x and [x[0][1],L[x[0][0]].split(' ',2)[2]] or None
        f.write(json.dumps(dict(g,bank_outside=len(acc),bank_false=len(fal),bank_nocode=0,bank_stop=0,first_false=s(fal),first_nocode=None,first_outside=s(acc)))+'\n');f.flush()
