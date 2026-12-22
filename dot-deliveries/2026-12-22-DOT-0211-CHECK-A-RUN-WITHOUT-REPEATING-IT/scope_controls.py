"""Four ordinary contract controls; parameter records only stream extent."""
from checker import verify
import json,sys
from copy import deepcopy
x=json.load(open("DESK-RECORDS.json"))["own"]
a=x["literal-paid"]
b=deepcopy(a["start"]);b["context"]["schedule"]="unspecified"
assert verify(b,a["rows"])[0]=="OUTSIDE"
n=int(sys.argv[1]); r=verify(a["start"],a["rows"]*n)
print("extent",len(a["rows"])*n,"result",r)
assert r[0]=="CAPPED"
assert verify(a["start"],[])[0]=="NO"
assert verify(x["local-paid"]["start"],a["rows"])[0]=="NO"
print("ordinary scope/cap/empty/wrong-start controls 4/4")
