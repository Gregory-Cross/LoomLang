import sys,time,hashlib; sys.path.insert(0,sys.argv[1]); import made,rig
s,_=made.start(made.FAMILIES["lets-74"],133); x=rig.raw(s); u,m=rig.whole(rig.raw(made.start(made.FAMILIES["lets-74"],6)[0])); exe=rig.link(u)
t=time.time(); c,g,e,l=rig.run(exe,x); t1=time.time()-t; t=time.time(); c2,o,_=rig.reference(x,timeout=60); print(rig.TREE.name,"D",m["stack"]["D"],"image %.1f s"%t1,"evaluator %.1f s"%(time.time()-t),"exit",c,len(g),"equal",o==g)
