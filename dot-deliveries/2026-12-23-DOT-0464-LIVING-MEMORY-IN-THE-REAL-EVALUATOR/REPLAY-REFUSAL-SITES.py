import pathlib,json,sys
p=pathlib.Path(sys.argv[1]);rows=[json.loads(x) for x in p.read_text().splitlines()]
s={'work':[0,0],'construction':[0,0],'live':[0,0]}
for x in rows:
 if x['actual_outcome'] not in s:continue
 site=x['model_last'];site=[site[0], 'entry'if site[1]=='$entry'else site[1]]
 ok=x['actual_stop'] and x['actual_stop'][:2]==site
 s[x['actual_outcome']][0]+=1;s[x['actual_outcome']][1]+=bool(ok)
print(json.dumps(s))
