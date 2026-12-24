# base against the untouched interpreter, event by event; and: no local ever reads a place already given up
import sys,json,glob,importlib.util
def load(n,p):
    s=importlib.util.spec_from_file_location(n,p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
S=sys.argv[1]; o=load("o",S+"/oracle/oracle.py"); a=load("a",S+"/m1/alive.py")
class Watch(o.Run):
    reads_seen=0
    def event(self,d,site,kind,*r,**k):
        if self.calls:
            if not hasattr(self,"dead"): self.dead={}
            i=len(self.calls)-1; pl=self.calls[i]; dead=self.dead.setdefault(id(pl),set())
            node=self.defs[d]["sites"][site]
            if kind=="local":
                j=max(j for j,(n,_) in enumerate(pl) if n==node[1])
                assert id(pl[j]) not in dead,(d,site); self.reads_seen+=1
            for q in pl:
                if q[0] is not None and q[0] not in self.readable[i]: dead.add(id(q))
            self.keep=getattr(self,"keep",[]); self.keep.append(list(pl)); self.keep.append(pl)
        super().event(d,site,kind,*r,**k)
n=0;ends={}
for p in sorted(glob.glob(S+"/shelfrec/*.start.json")):
    doc=json.load(open(p)); x=o.Run(doc).run(); y=a.Run(doc).run()
    assert x.events==y.events and x.end==y.end and x.largest==y.largest,p
    e=str(x.end.get("stop") or list(x.end)[-1]); ends[e]=ends.get(e,0)+1
    if len(x.events)<4000:
        for g in (False,True): n+=Watch(doc,names="last",last_go=g).run().reads_seen
print("ok",n,ends)
