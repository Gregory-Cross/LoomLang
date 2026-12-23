"""flat.py PROGRAM.json out.txt [def:site=lit ...] [entry=name]: flatten a program graph for e3.hpp; each mutation replaces a site by a literal."""
import json,sys
CH={'option':0,'order':1,'truth':2,'code':3}
LIT={'zero':0,'one':1,'two':2,'three':3,'four':4,'five':5,'six':6,'empty':(), 'none':(0,0),'true':(2,1),'false':(2,0)}
def flat(P,muts=(),entry=None):
    names=list(P['definitions']);di={n:i for i,n in enumerate(names)};ln=list(LIT);li={k:i for i,k in enumerate(ln)}
    o=[str(len(ln))]
    for k in ln:
        v=LIT[k];o.append('n %d'%v if type(v)==int else 'e' if v==() else 'c %d %d'%v)
    o.append('%d %d'%(len(names),di[entry or P['entry']]))
    mm={}
    for d,s,l in muts:mm[d,s]=l
    for n in names:
        D=P['definitions'][n];assert set(D)=={'parameters','sites','root'},D.keys()
        slot={n+'.'+p:i for i,p in enumerate(D['parameters'])};S=dict(D['sites'])
        for s in S:
            if (n,s) in mm:S[s]=['literal',mm[n,s]]
        si={s:i for i,s in enumerate(S)}
        for s,x in S.items():
            if x[0]=='let':slot[n+'.'+s]=len(slot)
            if x[0]=='case_of':
                for a in range(len(x[3])):slot['%s.%s.b%d'%(n,s,a)]=len(slot)
        o.append('%s %d %d %d %d'%(n,len(D['parameters']),max(1,len(slot)),si[D['root']],len(S)))
        for s,x in S.items():
            k=x[0];a=b=c=-1;v=[]
            if k=='local':op=0;a=slot.get(x[1],0) if mm else slot[x[1]]
            elif k=='literal':op=1;a=li[x[1]]
            elif k=='let':op=2;a,b,c=si[x[1]],si[x[2]],slot[n+'.'+s]
            elif k=='call':op=3;a=di[x[1]];v=[si[z] for z in x[2]];assert len(v)==len(P['definitions'][x[1]]['parameters'])
            elif k=='tuple':op=4;v=[si[z] for z in x[1]]
            elif k=='case':op=5;a,b,c=CH[x[1]],x[2],si[x[3]]
            elif k=='case_of':
                op=6;a=si[x[1]];b=CH[x[2]];c=-1 if x[4] is None else si[x[4]]
                for i,(j,t) in enumerate(x[3]):v+=[j,si[t],slot['%s.%s.b%d'%(n,s,i)]]
            elif k=='prim':op={'add':7,'sub':8,'compare':9}[x[1]];a,b=(si[z] for z in x[2])
            elif k=='length':op=10;a=si[x[1]]
            elif k=='get':op=11;a,b=si[x[1]],si[x[2]]
            else:raise ValueError(k)
            o.append(' '.join(map(str,[s,op,a,b,c,len(v)]+v)))
    return '\n'.join(o)+'\n'
if __name__=='__main__':
    P=json.load(open(sys.argv[1]));m=[];e=None
    for x in sys.argv[3:]:
        if x.startswith('entry='):e=x[6:]
        else:
            a,l=x.split('=');d,s=a.split(':');m.append((d,s,l))
    open(sys.argv[2],'w').write(flat(P,m,e))
