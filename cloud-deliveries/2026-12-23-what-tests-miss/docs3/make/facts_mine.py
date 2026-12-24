"""facts.py with the new documents in place of its starts by hand"""
import json,os,pickle,sys
sys.path.insert(0,os.environ["S"]+"/in/cloud-deliveries/2026-12-23-text-checker/tools")
import facts
_P=facts.ProcessPoolExecutor
facts.ProcessPoolExecutor=lambda n,**k:_P(1,**k)      # one process at a time
rows=pickle.load(open(os.environ["S"]+"/e3/rows.pkl","rb"))
keep=[h for h in facts.HAND if h["start"]=="get-1-of-2"]      # its `unsent` needs this one
facts.HAND=keep+[json.loads(r[3]) for r in rows]
sys.exit(facts.main())
