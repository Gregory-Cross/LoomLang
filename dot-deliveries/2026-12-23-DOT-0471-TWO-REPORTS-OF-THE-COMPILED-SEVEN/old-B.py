from harness import *
from cases import *
for d in [limit('far-shift'),limit('width-guard',2000001),limit('record-bound',1536006),account(),second_visit()]:
 print(json.dumps(trial(d,'ordinary',ref=False)),flush=True)
