import sys,json
for ln in sys.stdin:
 item=json.loads(ln);d=item['doc'];
 for obs in ['ordinary','linked-exact']:
  print(json.dumps({'suite':item['group'],'name':item['name'],'scenario':'ample','op':item['name'],'observer':obs,'doc':json.dumps(d,separators=(',',':'))},separators=(',',':')))
