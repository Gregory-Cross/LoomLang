import sys,json
for line in sys.stdin:
 r=json.loads(line)
 if r['scenario']!='ample' and int(r['name'])%(10 if r['suite']=='grid' else 50)==0:print(line,end='')
