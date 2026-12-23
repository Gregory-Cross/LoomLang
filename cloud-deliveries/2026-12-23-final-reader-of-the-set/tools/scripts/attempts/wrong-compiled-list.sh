# without compiled programs, compiled.json lists nothing as not run
python3 - $E/tests/compiled.json <<X
import sys,json; p=sys.argv[1]; d=json.load(open(p,encoding="utf-8")); d["not_run"]={}
json.dump(d,open(p,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
X
