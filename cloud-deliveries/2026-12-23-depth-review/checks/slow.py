"""How long does an image take at a quarter and a half of its limit, beside the evaluator?   python3 slow.py   with TREE = the tree"""
import sys,time; sys.path.insert(0,sys.path[0])
import made,rig,limit
for name in ("lets-74","params-3","waits-75"):
    t=time.time(); s,ta=made.start(made.FAMILIES[name],6); u,m=rig.whole(rig.raw(s)); print(name,m['frames'],m['stack']['D'],m['B'],m['T'],'finish',round(time.time()-t,1))
    exe=rig.link(u); D=m['stack']['D']
    for n in (D//4,D//2):
        s,ta=made.start(made.FAMILIES[name],n); x=rig.raw(s)
        t=time.time(); 
        try: c,o,e=rig.reference(x,timeout=40); a=time.time()-t
        except Exception as z: a=str(type(z)); o=b''
        t=time.time(); c,g,e,l=rig.run(exe,x); b=time.time()-t
        t=time.time(); lv=limit.levels(o,ta)[0] if o else None; print(n,'evaluator',a,'image',round(b,2),c,'levels',lv,round(time.time()-t,2),len(o),len(g),o==g,flush=True)
