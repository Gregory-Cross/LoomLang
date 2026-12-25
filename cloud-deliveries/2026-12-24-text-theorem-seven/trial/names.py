"""names.py: texts that the emitter doesn't write: names exchanged in document and text alike, so that text and document still agree. Does accepts take them? Does Lean admit the program? What does the image do?"""
import joint,lab,copy,json,subprocess,re
doc,D,L,K=lab.doc,lab.D,lab.L,lab.K
d=doc(dict(main=D("x","r",r=["tuple",["a","bb","c"]],a=L("main.x"),bb=K("one"),c=["call","g",["e"]],e=L("main.x")),g=D("y","s",s=["tuple",["t"]],t=L("g.y"))),dict(one=1),5)
S=lab.S; W=lab.WORK/"n"
def swap(o,pairs):
    s=o.decode()
    for a,b in pairs: s=s.replace(a,b)
    return s.encode()
def go(name,docpairs,textpairs):
    raw=swap(lab.raw(d),docpairs); (W/"d.json").write_bytes(raw)
    t=lab.a1_emit.emit(lab.raw(d),"production")[0]; t=swap(t,textpairs)
    # the digest of the changed document
    dg=lab.a1_emit.prepare(raw,"ordinary")[2]["subject"] if True else None
    old=lab.a1_emit.prepare(lab.raw(d),"ordinary")[2]["subject"]; t=t.replace(old.encode(),dg.encode()); (W/"t.c").write_bytes(t); (W/"l").write_text("%s %s\n"%(W/"d.json",W/"t.c"))
    v=subprocess.run([joint.TC,str(W/"l")],capture_output=True,text=True).stdout.split(" /")[0]
    (W/"j").write_bytes(raw); e=subprocess.run([joint.E4RUN,str(W/"j")],capture_output=True,text=True).stdout
    f=lab.image(d,harness=False,text=lambda p:p[:p.index('#include "a1.h"')]+t.decode())
    r,w=__import__("os").pipe(); a,b=__import__("os").pipe(); wire=lab.a1_emit.prepare(raw,"ordinary")[1]
    p=subprocess.run([str(f)],input=wire,capture_output=True,pass_fds=(w,b),env=dict(LOOM_M1_READY=str(w),LOOM_M2_LIVE=str(b),LOOM_M2_CHALLENGE="0"*32))
    for x in (r,w,a,b): __import__("os").close(x)
    z=lab.Result(); z.out=p.stdout; ev=joint.seen(z)["events"] if p.stdout else None
    print(name,"| textcheck4:",v,"| e4run:",e[:150],"| image exit",p.returncode,p.stderr[-100:],"| visits",[x[0] for x in ev or []])
go("as it is",[],[])
go("a site of main named entry",[('"bb"','"entry"')],[('"bb"','"entry"'),('"main.bb"','"main.entry"')])
go("root of main named entry",[('"r"','"entry"')],[('"r"','"entry"'),('"main.r"','"main.entry"')])
go("a site of g named entry",[('"t"','"entry"')],[('{"t"','{"entry"'),('"g.t"','"g.entry"')])
