import sys,runpy,os
seen=set()
def h(e,a):
    if e=="open" and isinstance(a[0],(str,bytes)): seen.add(os.path.abspath(os.fsdecode(a[0])))
sys.addaudithook(h)
sys.argv=sys.argv[1:]
sys.path[0]=os.path.dirname(sys.argv[0])
try: runpy.run_path(sys.argv[0],run_name="__main__")
except SystemExit: pass
t=sys.argv[2].rstrip("/")+"/"
print("OPENED IN TREE:"); [print(" ",p[len(t):]) for p in sorted(seen) if p.startswith(t)]
print("MODULES IN TREE:"); [print(" ",n,m.__file__[len(t):]) for n,m in sorted(sys.modules.items()) if (getattr(m,"__file__",None) or "").startswith(t)]
