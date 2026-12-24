"""frun.py CHECKS_FOLDER K/N [WORDS]: the faults of that check.py, one after another, each printed when it is done."""
import sys,importlib.util,re
spec=importlib.util.spec_from_file_location("check",sys.argv[1]+"/check.py"); c=importlib.util.module_from_spec(spec); spec.loader.exec_module(c)
k,n=map(int,sys.argv[2].split("/")); word=sys.argv[3] if len(sys.argv)>3 else ""
rows=[f for f in c.FAULTS if re.search(word,f[0])][k::n]; good=0
for f in rows:
    ok,text=c.fault(f); good+=ok; print(text,flush=True)
print(f"{good} of {len(rows)} noticed where they are due",flush=True)
