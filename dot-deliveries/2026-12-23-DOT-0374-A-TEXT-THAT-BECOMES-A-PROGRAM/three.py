import sys,pathlib,json,collections
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent));import notation as N
p=pathlib.Path(sys.argv[1]);ev=pathlib.Path(sys.argv[2]);lock=pathlib.Path(sys.argv[3]);base=next((p/'inputs/dot-deliveries').glob('*0371*'))
sys.path.insert(0,str(base));import gallery as G
out=p/'delivery';w=p/'work';(out/'checkers').mkdir(exist_ok=True);(w/'native').mkdir(exist_ok=True)
choices=[('prime','addmod','s4','s5','01-prime'),('shortest','edgesFinite','s000','s001','02-distance'),('groups','eq','s000','s001','08-group')]
for name,d,s,c,key in choices:
 t=N.load((base/'templates'/f'{name}.json').read_bytes());g=t['program'];src=N.inverse(g);f=g['definitions'][d];x=f['sites'][s];y=f['sites'][c];assert x[1]==c and y[:2]==['prim','compare']
 lines=src.splitlines();active=False;replaced=0;new=['# Exact '+name+' checker. All named sites preserve the prior E3 graph.']
 for line in lines:
  if line.startswith('def '):active=line.startswith('def '+d+'(')
  if active and line.startswith('  '+s+' = '):
   new.append('  '+s+' = comparebranch('+','.join([c,*y[2],*[a[1] for a in x[3]]])+')');replaced+=1
  elif active and line.startswith('  '+c+' = '):replaced+=1
  else:new.append(line)
 assert replaced==2
 text='\n'.join(new)+'\n';g2,mp,dat=N.parse(text,external_pool=True);assert N.canonical(g)==N.canonical(g2)
 dest=out/'checkers'/f'{name}.loom';dest.write_text(text)
 (w/'native'/f'{name}.map.json').write_bytes(N.canonical(mp))
 print(json.dumps(dict(kind='source',name=name,lines=len(new),sites=sum(len(f['sites']) for f in g['definitions'].values()),definitions=len(g['definitions']),graph_sha256=N.sha(N.canonical(g2)),source_sha256=N.sha(text.encode()),compare_location=mp['sites'][d][c],branch_location=mp['sites'][d][s])),flush=True)
 for lab,example,W in [('true',key,1000000),('false',key+'-false',1000000),('cut',key,0)]:
  q=N.load((base/'examples'/f'{example}.json').read_bytes());doc,ex=G.make_start(name,q,W,1000000);assert N.canonical(doc['program'])==N.canonical(g)
  doc2=dict(doc,program=g2);assert N.canonical(doc)==N.canonical(doc2)
  rc,b,e=N.execute(doc,ev,lock);rc2,b2,e2=N.execute(doc2,ev,lock)
  key2=name+'-'+lab
  (w/'native'/f'{key2}.baseline.jsonl').write_bytes(b);(w/'native'/f'{key2}.text.jsonl').write_bytes(b2);(w/'native'/f'{key2}.start.json').write_bytes(N.canonical(doc2))
  status=N.locate(b2,mp) if rc2==0 and not e2 else {'status':'UNKNOWN','exit':rc2}
  assert rc==rc2==0 and not e and not e2 and b==b2,(name,lab,rc,rc2)
  print(json.dumps(dict(kind='native',name=name,case=lab,match=True,original_input_sha256=N.sha(N.canonical(doc)),translated_input_sha256=N.sha(N.canonical(doc2)),record_sha256=N.sha(b2),bytes=len(b2),observed=status,expected_tag=ex),ensure_ascii=False),flush=True)
