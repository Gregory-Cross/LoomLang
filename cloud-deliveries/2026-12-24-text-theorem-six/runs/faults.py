import importlib.util,sys
spec=importlib.util.spec_from_file_location("check",sys.argv[1]+"/checks/check.py"); c=importlib.util.module_from_spec(spec); spec.loader.exec_module(c)
g=n=0
for i in map(int,sys.argv[2].split(",")):
    try: ok,t=c.fault(c.FAULTS[i])
    except Exception as e: ok,t=False,f"BROKEN OFF {c.FAULTS[i][0]} {type(e).__name__}"
    g+=ok; n+=1; print(i,t,flush=True)
print(g,"of",n,flush=True)
