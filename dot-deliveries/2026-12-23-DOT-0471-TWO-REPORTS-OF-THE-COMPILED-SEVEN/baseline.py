from harness import *
from cases import *
fcntl.flock(lock,fcntl.LOCK_EX)
try:build_ref()
finally:fcntl.flock(lock,fcntl.LOCK_UN)
for d in [pre('a4-pair','builtin'),pre('a3b-pair','builtin'),limit('far-shift')]:
 print(json.dumps(trial(d,'ordinary',ref=d['context']['descriptors']['profile']!='a4-pair')),flush=True)
