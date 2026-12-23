from harness import *
from cases import *
d=limit('funded-r1',1)
d['pool'].pop('amount');d['program']['definitions']['d']['sites']['b']=['literal','one']
print(json.dumps(trial(d,'ordinary',ref=False)),flush=True)
