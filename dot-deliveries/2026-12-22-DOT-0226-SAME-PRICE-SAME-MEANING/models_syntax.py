"""Two deliberately separate *paper* executors; no compiler imports.
Terms (op, children...) / local(index) / literal(n). Sites are written paths.
Value references (content, name, paid ordinal); names normalized.
"""
import hashlib
import itertools
import json
import time

L=lambda i:("lit",i)
R=lambda i:("local",i)
T=lambda *xs:("tuple",*xs)
A=lambda x,y:("add",x,y)
S=lambda x,y:("sub",x,y)
G=lambda x,y:("get",x,y)
N=lambda x:("length",x)
B=lambda x,y:("let",x,y)
K=lambda *xs:("call",*xs)
J=lambda *xs:("tail",*xs)

class Cut(Exception):
    pass

class Tree:
    def __init__(self,w,c,selection):
        self.w=w; self.c=c; self.selection=selection
        self.names={i:("pool",i) for i in range(8)}
        self.names[()]=("empty",); self.names[None]=("none",)
        self.f=0; self.a=0; self.vis={}; self.rows=[]; self.sample=None
    def pay(self,op,site,activation,operands,result=None):
        v=self.vis.get(site,0)+1; self.vis[site]=v
        values=[x[0] for x in operands]
        widths=[x.bit_length() or 1 if type(x)==int else 1 for x in values]
        w=1; c=0; formed=False; ar=False; route=op
        if op=="tuple":
            w=sum(widths)+len(values)+1; c=len(values)+1; result=tuple(values); formed=True
        elif op=="get":
            t,i=values; w=sum(widths)+1
            result=t[i] if type(t)==tuple and type(i)==int and i<len(t) else None
            route=("inside" if type(t)==tuple and type(i)==int and i<len(t) else
                   "outside" if type(t)==tuple and type(i)==int else "wrong-kind")
        elif op=="length":
            t=values[0]
            if type(t)==tuple:
                result=len(t); c=result.bit_length() or 1; w=1+c; formed=True
            else:
                result=None; w=widths[0]+1; route="wrong-kind"
        elif op in ("add","sub"):
            x,y=values
            if type(x)==type(y)==int:
                a,b=widths; m=max(a,b); p=(2*(a+b+2)).bit_length()
                w=a+b+3*(m+1)+4*p if op=="add" else a+b+a+4*p+2*(m+1)
                result=x+y if op=="add" else max(x-y,0)
                c=result.bit_length() or 1; ar=True; formed=True
            else:
                result=None; w=sum(widths)+1; route="wrong-kind"
        operands=tuple((x[1],x[2]) for x in operands)
        if self.w<w or self.c<c:
            if ar and self.w<w:
                if op=="add": lo,hi=(a+1,a+1) if a==b and a>=2 else (m,m+1)
                elif a<b: lo,hi=1,1
                elif a==b: lo,hi=1,max(1,a-1)
                elif a==b+1: lo,hi=1,a
                else: lo,hi=a-1,a
                deficit=(w-self.w,(max(0,lo-self.c),max(0,hi-self.c)))
                q=(w,None); phase="work-unmeasured"
            else:
                deficit=(max(0,w-self.w),max(0,c-self.c)); q=(w,c)
                phase="work" if self.w<w else "construction-release" if ar else "construction"
            self.rows.append((site,v,activation,op,route,operands,phase,q,deficit,None,(self.w,self.c)))
            raise Cut
        self.w-=w; self.c-=c
        if formed and result not in self.names:
            self.f+=1; self.names[result]=("formed",self.f)
        name=None if op=="call" else self.names[result]
        ordinal=len(self.rows)+1
        self.rows.append((site,v,activation,op,route,operands,"commit",(w,c),(0,0),name,(self.w,self.c)))
        if (site,v)==self.selection: self.sample=((w,c),(self.w,self.c))
        return (result,name,ordinal)
    def eval(self,node,site,env,act,aux):
        op=node[0]
        if op in ("lit","local"):
            val=node[1] if op=="lit" else env[node[1]][0]
            return self.pay(op,site,act,(),val)
        if op=="let":
            v=self.eval(node[1],site+(0,),env,act,aux)
            return self.eval(node[2],site+(1,),env+(v,),act,aux)
        args=tuple(self.eval(x,site+(i,),env,act,aux) for i,x in enumerate(node[1:]))
        if op in ("call","tail"):
            paid=self.pay("call",site,act,args)
            self.a+=1
            if op=="tail": return ("jump",args,self.a)
            cur=args; ac=self.a
            while True:
                val=self.eval(aux,(1,),cur,ac,aux)
                if val[0]!="jump": break
                _,cur,ac=val
            return val[:2]+(paid[2],)
        return self.pay(op,site,act,args)
    def run(self,top,aux,offered):
        try:
            entry=self.pay("entry",(-1,),0,(),offered)
            result=self.eval(top,(0,),(entry,),0,aux)
            end=("return",result[:2])
        except Cut:
            end=("cut",self.rows[-1][6].split("-")[0])
        return (tuple(self.rows),end,(self.w,self.c),self.sample or ((0,0),(self.w,self.c)))

def compile_term(node,path,code):
    op=node[0]
    if op=="lit":
        code.append(("lit",path,node[1])); return
    if op=="local":
        code.append(("local",path,node[1])); return
    if op=="let":
        compile_term(node[1],path+(0,),code)
        code.append(("bind",path,0))
        compile_term(node[2],path+(1,),code)
        code.append(("unbind",path,0))
        return
    for j,child in enumerate(node[1:]):
        compile_term(child,path+(j,),code)
    code.append((op,path,len(node)-1))

def build(top,aux):
    c0=[]; c1=[]
    compile_term(top,(0,),c0); c0.append(("finish",(0,),0))
    compile_term(aux,(1,),c1); c1.append(("finish",(1,),0))
    return c0,c1

class Plan:
    def __init__(self,gas,fuel,selection):
        self.left=[gas,fuel]
        self.pick=selection; self.count=0; self.serial=0
        self.dict={x:("pool",x) for x in range(8)}
        self.dict.update({():("empty",),None:("none",)})
        self.at={}; self.log=[]; self.s=None
    def step(self,kind,site,activation,refs,literal=None):
        seen=self.at.setdefault(site,0)+1; self.at[site]=seen
        data=[r[0] for r in refs]
        size=lambda z:len(bin(z))-2 if isinstance(z,int) else 1
        h=list(map(size,data)); need=[1,0]; value=literal; make=False; measured=False
        path=kind
        if kind=="tuple":
            value=tuple(data); need=[1+len(data)+sum(h),1+len(data)]; make=True
        if kind=="length":
            if isinstance(data[0],tuple):
                value=len(data[0]); need=[1+size(value),size(value)]; make=True
            else:
                value=None; need=[h[0]+1,0]; path="wrong-kind"
        if kind=="get":
            x,y=data; need=[h[0]+h[1]+1,0]
            if not isinstance(x,tuple) or not isinstance(y,int): path="wrong-kind"; value=None
            elif y>=len(x): path="outside"; value=None
            else: path="inside"; value=x[y]
        if kind in ("add","sub"):
            x,y=data
            if isinstance(x,int) and isinstance(y,int):
                a,b=h; M=max(h); P=len(bin(2*(sum(h)+2)))-2
                if kind=="add": value=x+y; need[0]=sum(h)+M+1+4*P+2*(M+1)
                else: value=x-y if x>=y else 0; need[0]=sum(h)+a+4*P+2*(M+1)
                need[1]=size(value); measured=True; make=True
            else:
                need=[sum(h)+1,0]; value=None; path="wrong-kind"
        witness=tuple((r[1],r[2]) for r in refs)
        prefix=(site,seen,activation,kind,path,witness)
        if need[0]>self.left[0] or need[1]>self.left[1]:
            if measured and need[0]>self.left[0]:
                if kind=="add":
                    widths=[a+1] if a==b and a>=2 else [M,M+1]
                elif a<b: widths=[1]
                elif a==b: widths=list(range(1,max(1,a-1)+1))
                elif a==b+1: widths=list(range(1,a+1))
                else: widths=[a-1,a]
                possibilities=[max(0,k-self.left[1]) for k in widths]
                ds=(need[0]-self.left[0],(min(possibilities),max(possibilities)))
                self.log.append(prefix+("work-unmeasured",(need[0],None),ds,None,tuple(self.left)))
            else:
                ds=tuple(max(0,x-y) for x,y in zip(need,self.left))
                phase="work" if ds[0] else ("construction-release" if measured else "construction")
                self.log.append(prefix+(phase,tuple(need),ds,None,tuple(self.left)))
            raise Cut
        for j in (0,1): self.left[j]-=need[j]
        if make:
            if value not in self.dict:
                self.count+=1; self.dict[value]=("formed",self.count)
        identity=None if kind=="call" else self.dict[value]
        self.log.append(prefix+("commit",tuple(need),(0,0),identity,tuple(self.left)))
        if (site,seen)==self.pick: self.s=(tuple(need),tuple(self.left))
        return value,identity,len(self.log)
    def run(self,code,offered):
        try:
            first=self.step("entry",(-1,),0,(),offered)
            # frame = code id, pc, activation, environment, value stack, return producer
            fs=[[0,0,0,[first],[],None]]
            while fs:
                f=fs[-1]; op,site,n=code[f[0]][f[1]]; f[1]+=1
                a=f[2]; env=f[3]; stack=f[4]
                if op=="lit": stack.append(self.step(op,site,a,(),n))
                elif op=="local": stack.append(self.step(op,site,a,(),env[n][0]))
                elif op=="bind": env.append(stack.pop())
                elif op=="unbind": env.pop()
                elif op=="finish":
                    assert len(stack)==1
                    ans=stack.pop(); old=fs.pop()
                    if fs: fs[-1][4].append(ans[:2]+(old[5],))
                    else: end=("return",ans[:2])
                else:
                    vals=stack[-n:] if n else []
                    if n: del stack[-n:]
                    if op not in ("call","tail"):
                        stack.append(self.step(op,site,a,vals))
                        continue
                    paid=self.step("call",site,a,vals)
                    self.serial+=1
                    if op=="tail":
                        assert not stack
                        f[1]=0; f[2]=self.serial; f[3]=list(vals)
                    else:
                        fs.append([1,0,self.serial,list(vals),[],paid[2]])
        except Cut:
            end=("cut",self.log[-1][6].split("-")[0])
        return tuple(self.log),end,tuple(self.left),self.s or ((0,0),tuple(self.left))

def panel():
    for k,x,y,z,v in itertools.product(range(5),range(8),range(8),range(8),range(2)):
        # x is offered, y,z literal; v swaps context and producer layout.
        l,r=(L(y),L(z)) if v==0 else (L(z),L(y))
        if k==0: top=T(R(0),l,r) if not v else T(l,R(0),r)
        elif k==1: top=B(T(R(0),l),G(R(1),r)) if not v else B(T(l,R(0)),G(R(1),r))
        elif k==2: top=K(R(0),l,r) if not v else K(l,R(0),r)
        elif k==3: top=A(R(0),l) if not v else S(R(0),l)
        else: top=G(T(l,r),R(0)) if not v else N(T(l,r,R(0)))
        # z distinguishes every program even in k=3; includes auxiliary when uncalled.
        aux=T(R(0),R(0),R(1),R(2)) if k==2 else T(L(y if k==3 and v==1 else z),R(0))
        yield (k,x,y,z,v),x,top,aux
def loops():
    for x,y in itertools.product(range(4),repeat=2):
        yield ("tail",x,y),x,K(R(0),L(y)),J(R(1),R(0))
def shift(node):
    if node[0]=="local": return ("local",node[1]+1)
    if node[0]=="lit": return node
    return (node[0],*(shift(a) for a in node[1:]))
def syntax_panel():
    for key,x,top,aux in panel():
        yield key,0,B(L(x),shift(top)),aux
def compare():
    start=time.monotonic(); programs=0; attempts=0; ends={}; digest=hashlib.sha256(); kinds={}
    distinct=set()
    for key,x,top,aux in itertools.chain(syntax_panel(),loops()):
        syntax=(top,aux) if key[0]!="tail" else (x,top,aux)
        assert syntax not in distinct, ("duplicate",key)
        distinct.add(syntax)
        program_key=json.dumps([key,x,top,aux],separators=(",",":")); digest.update(program_key.encode())
        code=build(top,aux); selection=((0,1,1) if key[0]==1 else (0,1) if key[0]!="tail" else (0,),1)
        isloop=key[0]=="tail"
        if not isloop:
            a=Tree(1000,100,selection).run(top,aux,x)
            b=Plan(1000,100,selection).run(code,x)
            assert a==b,(key,"ample",a,b)
            W=1000-a[2][0]; C=100-a[2][1]
            attempts+=1
            ends[a[1][0]] = ends.get(a[1][0],0)+1
        else: W,C=24,4
        for w,c in itertools.product(range(W+1),range(C+1)):
            a=Tree(w,c,selection).run(top,aux,x)
            b=Plan(w,c,selection).run(code,x)
            assert a==b,(key,w,c,a,b)
            attempts+=1
            outcome=a[1][0]+(":"+a[1][1] if a[1][0]=="cut" else "")
            ends[outcome]=ends.get(outcome,0)+1
            digest.update(repr((w,c,a)).encode())
        programs+=1; kinds[str(key[0])]=kinds.get(str(key[0]),0)+1
        if programs%128==0:
            print("progress",programs,attempts,flush=True)
        if time.monotonic()-start>90:
            print("CAP after completed program"); break
    print(json.dumps({"programs":programs,"starts":attempts,"outcomes":ends,"by_family":kinds,
          "digest":digest.hexdigest(),"elapsed_seconds":time.monotonic()-start},sort_keys=True))
if __name__=="__main__":
    compare()
