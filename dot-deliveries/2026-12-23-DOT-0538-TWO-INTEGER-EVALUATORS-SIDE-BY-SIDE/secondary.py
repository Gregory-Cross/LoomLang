import sys,json
mode=sys.argv[1] if len(sys.argv)>1 else 'all'
for line in sys.stdin:
 r=json.loads(line)
 if (mode=='all' or r['suite']==mode) and r['scenario']!='ample' and int(r['name'])%(10 if r['suite']=='grid' else 50)==0:print(line,end='')
