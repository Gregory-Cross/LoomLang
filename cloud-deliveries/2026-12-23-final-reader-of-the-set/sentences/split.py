import json,random
T="/tmp/w/repo/compiler/m2/editions/E3/tests/"
L=lambda p:[json.loads(x) for x in open(p)]
old={json.dumps(r,sort_keys=1) for r in L("old.jsonl")}
now=L(T+"sentences.jsonl")
new=[r for r in now if json.dumps(r,sort_keys=1) not in old]
rest=[r for r in now if json.dumps(r,sort_keys=1) in old]
random.seed(20261223); fifty=random.sample(rest,50)
json.dump(new,open("new.json","w"),ensure_ascii=False);json.dump(fifty,open("fifty.json","w"),ensure_ascii=False)
print(len(new),len(rest))
def pr(rs,p):
    for i,r in enumerate(rs):
        print(p+str(i),r["section"],"|",r["words"][:430],"|","T "+" ".join(r["tests"]) if r.get("tests") else "W "+" ".join(r["written"]) if r.get("written") else "WHY "+str(r.get("why")))
pr(new,"n"); print(); pr(fifty,"o")
