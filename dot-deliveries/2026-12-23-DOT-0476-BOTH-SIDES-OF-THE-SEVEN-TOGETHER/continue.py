from panel import *
for idx,d in enumerate(pre_mode()):
 if idx<16:continue
 for o in ('ordinary','linked-exact'):print(json.dumps(trial(d,o)),flush=True)
