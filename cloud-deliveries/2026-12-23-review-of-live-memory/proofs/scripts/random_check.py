"""Random programs: the reviewer's evaluator alone (all moments), and against the image."""
import sys,os,collections,time,json,random
S=os.environ["S"]; sys.path.insert(0,S+"/rev/checks")
from runner import run,envelope
from own import *; from gen import program
IM=S+"/build-new/evaluator"
def ending(lines):
    p=lines[-1]["projection"]
    for k in("result","failure","stop"):
        if k in p: return k,p[k]
def image_view(lines):
    ch=[(f["values"],f["rooms"],f["growth"],f["affordable"]) for l in lines if l["kind"]=="private-event" for f in l["fragments"] if f["phase"]=="LiveCheck"]
    paid=[tuple(l["event_debit"]) for l in lines if l["kind"]=="private-event" and l["phase"]=="Commit"]
    return ch,paid,lines[-1]["largest_alive"],ending(lines)
def same(r,lines):
    ch,paid,la,(k,v)=image_view(lines)
    e=r.end
    if e[0]=="result": ok=k=="result"
    elif e[0]=="failure": ok=k=="failure"
    elif e[0]=="refused": ok=(k=="stop" and v=={"axis":e[1]})
    else: ok=(k=="stop" and "cause" in v)
    return ok and ch==r.checks and paid==[x[3:] for x in r.events] and la==r.peak
def random_stop(d,r,rnd):
    if not r.events: return None
    a,b,_,_,_=rnd.choice(r.events)
    n=sum(1 for x in r.events if x[:2]==(a,b))
    return {"selection":[a,b,rnd.randrange(1,n+1)],"after":rnd.choice(["before-quote","hold","commit"]),"cause":"x"}
if __name__=="__main__":
    a,b,img=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]=="image"
    t=time.time(); tally=collections.Counter(); st={}; rows=collections.Counter(); bad=0; agree=0; rej=collections.Counter()
    for seed in range(a,b):
        if time.time()-t>200: print("CAPPED at seed",seed); break
        d=envelope(program(seed)); r=Run(d).go()
        rnd=random.Random(seed)
        if rnd.random()<.5:
            sc=random_stop(d,r,rnd)
            if sc: d["context"]["schedule"]=sc; r=Run(d).go()
        if rnd.random()<.5: d["grant"]["L"]=rnd.randrange(0,r.peak+1); r=Run(d).go()
        tally[r.end[0]+(":"+str(r.end[1]) if r.end[0] in("refused","stop") else "")]+=1
        for x in r.events: rows[x[2]]+=1
        for k,v in r.stats.items(): st[k]=min(v,st.get(k,99))
        if img:
            code,lines,err,_=run(IM,d)
            if code==2 and not lines:
                rej[err.split(" at ")[0].strip()[:70]]+=1; continue
            agree+=1
            if code or not lines or not same(r,lines):
                bad+=1
                if bad<4: print("DIFFERS",seed,code,err[:300],r.end,r.peak, lines and "projection" in lines[-1] and image_view(lines)[2:], json.dumps(lines[-1])[:300] if lines and "projection" not in lines[-1] else "")
    print("programs",sum(tally.values()),"compared with the image",agree,"differences",bad,"not admitted",dict(rej)); print(dict(tally)); print("events",dict(rows)); print("least free places by moment",st)
