import sys,json
for line in sys.stdin:
 r=json.loads(line)
 if r['scenario']=='ample':print(line,end='')
