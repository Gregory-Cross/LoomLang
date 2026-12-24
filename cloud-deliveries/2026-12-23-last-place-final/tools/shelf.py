"""shelf.py: program 14 of the shelf on 24 numbers, compiled and evaluated, both observers, the answer held against n % 3. TREE has the example."""
import runpy,json,os,sys,random
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import lab
R=runpy.run_path(os.environ["TREE"]+"/examples/run.py",run_name="x"); n=os.environ["TREE"]+"/examples/14-divisible-by-three/"
t=json.load(open(n+"program.json")); at=None; c={}
def go(data,o,w=10**7,cc=10**6):
    raw=R["make_start"](t,"value",dict(data=data,grant=dict(W=w,C=cc)),"a4-pair")[1]
    img=lab.image(lab.texts(raw),lab.WORK/"shelf"); want=lab.evaluated(raw,o); got=lab.run(img,raw,o); return lab.judge(want,got),json.loads(want[1].splitlines()[-1])["projection"].get("result")
r=random.Random(3)
for i in range(24):
    n_=r.choice([0,1,2,3,5,6,3**60,3**60+1,r.getrandbits(80),r.getrandbits(200)]); d=[int(x) for x in bin(n_)[2:]]
    v,res=go(d,lab.BOTH[i%2]); assert res==("truth.1(⟨⟩)" if n_%3==0 else "truth.0(⟨⟩)"),(n_,res); c[v]=c.get(v,0)+1
print(c, go([1,2,1],"ordinary"), go([],"ordinary"))
