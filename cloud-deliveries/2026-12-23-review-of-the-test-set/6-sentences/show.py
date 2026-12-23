import json,sys
for l in open(sys.argv[1]):
  r=json.loads(l); print(r['id'],len(r['noticed']),'/',len(r['noticed'])+len(r['not_noticed']),'whole',r['whole_set'],'|',r['breaks'][:75],'| MISS:',*r['not_noticed'][:3],'| OTH',*r['others'][:3])
