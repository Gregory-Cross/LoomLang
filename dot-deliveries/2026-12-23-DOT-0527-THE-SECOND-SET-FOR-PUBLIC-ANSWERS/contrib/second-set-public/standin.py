"""Independent bounded E3 page subset, not a complete document reader."""
import sys,json
sys.set_int_max_str_digits(0)
class Stop(Exception):
    def __init__(self,ending,details):self.ending=ending;self.details=details
class Unsupported(Exception):pass
def bits(x):return max(1,x.bit_length())
def h(x):return bits(x) if type(x)==int else 1
def show(x):
    if type(x)==int:return str(x)
    if type(x)==tuple and len(x)==3 and x[0]=='case':return x[1][0]+'.'+str(x[1][1])+'('+show(x[2])+')'
    return '⟨'+','.join(map(show,x))+'⟩'
def public(x):return x if type(x)==int else show(x)
NONE=('case',('option',0),[])
def evaluate(d,linked):
    pool={}; raw=d['pool']
    def value(n):
        if n in pool:return pool[n]
        v=raw[n]
        if type(v)==int:x=v
        elif v[0]=='natural':x=int(v[2][::-1],2)
        elif v[0]=='tuple':x=[value(a) for a in v[1]]
        elif v[0]=='case':x=('case',(v[1],v[3]),value(v[4]))
        else:raise Unsupported()
        pool[n]=x;return x
    prog=d['program']; defs=prog['definitions']; start=prog['entry'];grant=[d['grant']['W'],d['grant']['C']];remain=grant[:];sample=None;visits={};selection=d.get('selection');sched=d['context']['schedule'];events=0
    def pay(k,n,w,c):
        nonlocal sample,events
        events+=1
        if events>100000:raise Unsupported()
        key=(k,n);visits[key]=visits.get(key,0)+1;here=[k,n,visits[key]]
        phase=sched['after'] if isinstance(sched,dict) and sched['selection']==here else None
        if phase=='before-quote':raise Stop('interrupted',{'cause':sched['cause']})
        for i,axis in enumerate(['work','construction']):
            if remain[i] < (w,c)[i]:raise Stop('cut',{'axis':axis})
        if phase=='hold':raise Stop('interrupted',{'cause':sched['cause']})
        remain[0]-=w;remain[1]-=c
        if selection==here:sample=([w,c],remain[:])
        if phase=='commit':raise Stop('interrupted',{'cause':sched['cause']})
    def run(k,args,depth=0):
        if depth>256:raise Unsupported()
        df=defs[k]; sites=df['sites']
        if 'root' not in df or len(args)!=len(df['parameters']):raise Unsupported()
        env={k+'.'+p:v for p,v in zip(df['parameters'],args)}
        def ev(n,env2):
            s=sites[n];op=s[0]
            if op in ('local','literal'):
                x=env2[s[1]] if op=='local' else value(s[1]);pay(k,n,1,0);return x
            if op=='let':
                x=ev(s[1],env2);return ev(s[2],dict(env2,**{k+'.'+n:x}))
            if op=='call':
                a=[ev(p,env2) for p in s[2]];pay(k,n,1,0);return run(s[1],a,depth+1)
            if op=='tuple':
                a=[ev(p,env2) for p in s[1]];pay(k,n,sum(map(h,a))+len(a)+1,len(a)+1);return a
            if op=='case':
                a=ev(s[3],env2);pay(k,n,h(a)+2,2);return ('case',(s[1],s[2]),a)
            if op=='length':
                a=ev(s[1],env2)
                if type(a)==list:pay(k,n,1+bits(len(a)),bits(len(a)));return len(a)
                pay(k,n,h(a)+1,0);return NONE
            if op=='get':
                a,b=ev(s[1],env2),ev(s[2],env2)
                if type(a)==list and type(b)==int and b<len(a):pay(k,n,2+bits(b),0);return a[b]
                pay(k,n,h(a)+h(b)+1,0);return NONE
            if op=='prim':
                a,b=[ev(p,env2) for p in s[2]]
                if type(a)!=int or type(b)!=int:pay(k,n,h(a)+h(b)+1,0);return NONE
                A,B=bits(a),bits(b);m=max(A,B);p=bits(2*(A+B+2))
                if s[1]=='add':x=a+b;pay(k,n,A+B+3*(m+1)+4*p,bits(x));return x
                if s[1]=='sub':x=max(a-b,0);pay(k,n,2*A+B+4*p+2*(m+1),bits(x));return x
                if s[1]=='compare':pay(k,n,A+B+4+4*p+(2*m if A==B else 0),2);return ('case',('order',0 if a<b else 1 if a==b else 2),[])
            raise Unsupported()
        return ev(df['root'],env)
    try:
        pay(start,'entry',1,0);x=run(start,[value(d['admissions'][d['offered'][0]])]);out={'end':'returned','result':public(x)}
    except Stop as s:out={'end':s.ending,'stop':s.details}
    out['paid']={'work':grant[0]-remain[0],'construction':grant[1]-remain[1]}
    if linked:out['selected_debit'],out['available']=sample or ([0,0],remain)
    return out
def main():
    args=sys.argv[1:];linked='--linked-exact' in args;paths=[x for x in args if x!='--linked-exact']
    if len(paths)!=1:return 1
    try:
        d=json.load(open(paths[0],encoding='utf8'));x=evaluate(d,linked)
        print(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')))
        return 0
    except (Unsupported,KeyError,TypeError,IndexError,RecursionError,ValueError):return 3
if __name__=='__main__':sys.exit(main())
