# every price formula of SHEET.md against the evaluator
import json,subprocess,random,concurrent.futures as cf
R="/home/visitor/w/LoomLang/";D=json.load(open(R+"docs/start/first.json")); bits=lambda n:max(1,n.bit_length()); random.seed(1)
E=["tuple",[]]; NONE=["case","option",2,0,"empty"]
def h(v): return bits(v) if isinstance(v,int) else 1
def run(pool,expr,ix):
    d=json.loads(json.dumps(D)); p={}; lab={}
    def put(v):
        k=json.dumps(v)
        if k in lab: return lab[k]
        w=v if isinstance(v,int) else ["tuple",[put(x) for x in v[1]]] if v[0]=="tuple" else [*v[:4],put(v[4])]
        lab[k]=n=f"p{len(lab)}"; p[n]=w; return n
    e=put(["tuple",[]]); n=put(["case","option",2,0,["tuple",[]]]); ls=[put(x) for x in pool]
    d.update(pool=p,admissions={"input":ls[0]},builtin_pool=[e,n],grant={"W":100000,"C":100000},selection=["main","q",1])
    s={"q":expr}; s.update({f"o{i}":["literal",l] for i,l in enumerate(ls)}); s={k:v for k,v in s.items() if k=="q" or k in ix}
    d["program"]["definitions"]["main"].update(root="q",sites=s); b=json.dumps(d).encode()
    r=subprocess.run(["/home/visitor/w/loom-linux/evaluator","mine/first","linked-exact","program-stdin",str(len(b))],input=b,capture_output=True)
    assert r.returncode==0,(r.stderr,expr,pool); rows=[json.loads(x) for x in r.stdout.splitlines()]; return rows[-1]["projection"]["selected_debit"],rows[-1]["projection"]["result"]
def show(v): return v if isinstance(v,int) else "⟨"+",".join(str(show(x)) for x in v[1])+"⟩" if v[0]=="tuple" else f"{v[1]}.{v[3]}({show(v[4])})"
no="option.0(⟨⟩)"
def rnd():
    k=random.random(); 
    if k<.6: return random.choice([0,1,2,3,random.randrange(300),random.randrange(1<<70)])
    if k<.85: return ["tuple",[random.randrange(9) for _ in range(random.randrange(5))]]
    return ["case","truth",2,random.randrange(2),random.randrange(9)]
def one(_):
    x,y=rnd(),rnd(); op=random.choice(["add","sub","compare","length","get","tuple","case"]); num=isinstance(x,int) and isinstance(y,int)
    if num: a,b=bits(x),bits(y); m=max(a,b); p=bits(2*(a+b+2))
    two=["o0","o1"]
    if op in("add","sub","compare"):
        ex=["prim",op,two]
        if not num: want=[h(x)+h(y)+1,0],no
        elif op=="add": want=[a+b+3*(m+1)+4*p,bits(x+y)],x+y
        elif op=="sub": want=[2*a+b+2*(m+1)+4*p,bits(max(x-y,0))],max(x-y,0)
        else: want=[a+b+4+4*p+(2*m if a==b else 0),2],f"order.{0 if x<y else 1 if x==y else 2}(⟨⟩)"
    elif op=="length":
        ex=["length","o0"]; two=["o0"]; t=not isinstance(x,int) and x[0]=="tuple"
        want=([1+bits(len(x[1])),bits(len(x[1]))],len(x[1])) if t else ([h(x)+1,0],no)
    elif op=="get":
        if random.random()<.7: x=["tuple",[random.randrange(9) for _ in range(4)]]; y=random.randrange(6)
        ex=["get",*two]; ok=not isinstance(x,int) and x[0]=="tuple" and isinstance(y,int) and y<len(x[1])
        want=([2+bits(y),0],show(x[1][y])) if ok else ([h(x)+h(y)+1,0],no)
    elif op=="tuple": ex=["tuple",two]; want=[h(x)+h(y)+3,3],f"⟨{show(x)},{show(y)}⟩"
    else: ex=["case","option",1,"o0"]; two=["o0"]; want=[h(x)+2,2],f"option.1({show(x)})"
    got=run([x,y],ex,two); return op,num,list(got)==[want[0],want[1]] ,(x,y,op,got,want)
import collections
with cf.ThreadPoolExecutor(8) as ex: res=list(ex.map(one,range(3000)))
print(collections.Counter((r[0],r[1],r[2]) for r in res)); print([r[3] for r in res if not r[2]][:3])
