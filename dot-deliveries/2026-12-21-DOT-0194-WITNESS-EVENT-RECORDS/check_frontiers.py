"""Check independently derived logical predictions against frozen writer records."""
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parent
def get(label):
    p=ROOT/"records"/(label+".json")
    assert 0<p.stat().st_size<2_000_000
    return json.loads(p.read_bytes())["run"]
def show(k,run):
    assert len(run["records"])<256
    return run["projection"]["projection"][k]
def main():
    r=get("V01-second-word-refuses")
    assert r["paid"]==[2,0] and r["available"]==[0,4]
    assert show("stop",r)=={"axis":"work"} and show("selected_debit",r)==[0,0]
    ev=[x for x in r["records"] if x["kind"]=="private-event"]
    assert [(x["site"],x["visit"]) for x in ev]==[("d.entry",1),("d.x",1),("d.x",2)]
    assert ev[-1]["requested"]==[1,0] and ev[-1]["event_debit"]==[0,0]

    s=get("V02-second-word-hook")
    assert s["paid"]==[2,0] and s["available"]==[38,4]
    assert show("available",s)==[39,4] and show("selected_debit",s)==[1,0]
    stop=s["records"][-1]["terminal"]["stop"]
    assert stop["site"]=="d.x" and stop["visit"]==2 and stop["committed_prefix"]==2

    t=get("V03-unreached-third-hook")
    assert t["outcome"]=="return" and t["paid"]==[31,2] and t["available"]==[9,2]
    assert show("available",t)==[37,4] and show("result",t)["alternative"]==1

    q=get("V04-three-open-one-closed")
    assert q["paid"]==[2,0] and show("stop",q)=={"cause":"frontier"}
    assert [tuple(x[k] for k in ("site","visit","activation")) for x in q["records"][-3:]]==[
        ("d.a2",1,1),("d.a1",1,1),("d.a0",1,1)]
    assert q["records"][-4]["terminal"]["stop"]["site"]=="d.leaf"

    x=get("V05-repeated-field-ordered")
    assert x["paid"]==[10,3] and show("selected_debit",x)==[7,3]
    a,b=[e for e in x["records"] if e["site"] in ("d.x","d.y")]
    assert a["terminal"]["commit"]["ord"]!=b["terminal"]["commit"]["ord"]
    st=[y for y in x["records"][-1]["fragments"] if y["kind"]=="Stage"]
    assert len(st)==1 and len(st[0]["slots"])==2 and st[0]["slots"][0]==st[0]["slots"][1]
    print("5/5 separately authored frontier predictions matched frozen logical records; no native wire replay.")
if __name__=="__main__":
    main()
