import sys,json,hashlib
from reader import read
sha=lambda b:hashlib.sha256(b).hexdigest()
for l in sys.stdin:
 x=json.loads(l);s=x['start'].encode()+b'\n';r=x['record'].encode();status,line,item=read(s,r,x['observer']);a=None
 if r:a=json.loads(r.splitlines()[-1]).get('projection',{}).get('result')
 print(json.dumps(dict(case=json.loads(s)['start'],observer=x['observer'],start_sha256=sha(s),record_sha256=sha(r),bytes=len(r),exit=x['exit'],verdict=status,first_line=line,item=item,hand_match=(type(a)==type(x['want']) and a==x['want']))))
