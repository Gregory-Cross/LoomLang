import copy
from PAIRS640 import a,b
from check_choices import compare,Different
x,y=copy.deepcopy(a),copy.deepcopy(b)
x["grant"]={"W":1,"C":1};y["grant"]={"W":10,"C":1}
try:compare(x,y)
except Different as exc:
 assert "outside program-document fragment" in str(exc)
 print("supplemental scope control: full start unsupported, cannot silently ignore grant")
else:raise AssertionError("unexpected pair approval")
