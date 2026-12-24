import json,sys,os
S=os.environ["S"]; d=json.load(open(S+"/shelf/03-recursive-sum-input-2.start.json")); n=int(sys.argv[1]); d["pool"]["shelf_input_2"]=n; d["start"]="deep-%d"%n; d["grant"]={"W":10**12,"C":10**12}
open(S+"/deep-%d.json"%n,"w").write(json.dumps(d,separators=(",",":")))
