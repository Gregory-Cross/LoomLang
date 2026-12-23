"""Corrected CLI refusal/ordered output identity and original tiny examples."""
import pathlib,sys,subprocess,tempfile,json,hashlib,copy
P=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(P/'0374'));import notation as N
exe=pathlib.Path(sys.argv[1]);lock=pathlib.Path(sys.argv[2]);sha=lambda b:hashlib.sha256(b).hexdigest()
rows=[];mal=json.load(open(P/'MALFORMED-CONTROLS.json'))
with tempfile.TemporaryDirectory()as td:
 T=pathlib.Path(td)
 for r in mal['cases']:
  if 'graph' not in r:continue
  a=T/'input';a.write_text(json.dumps(r['graph'],ensure_ascii=True))
  for name,cmd in [('explicit',[str(P/'0374/notation.py'),'inverse']),('nested',[str(P/'0379/notation.py'),'encode','nested']),('compact',[str(P/'0379/notation.py'),'encode','compact'])]:
   out=T/'out';assert not out.exists()
   z=subprocess.run([sys.executable,'-B',*cmd,str(a),str(out)],capture_output=True,timeout=3)
   rows.append({'case':r['case'],'form':name,'exit':z.returncode,'stderr':z.stderr.decode(errors='backslashreplace'),'wrote':out.exists(),'match':z.returncode==2 and not out.exists()and '/program' in z.stderr.decode(errors='replace')})
   if out.exists():out.unlink()
 a=T/'input';a.write_text(mal['duplicate_json'])
 for name,cmd in [('explicit',[str(P/'0374/notation.py'),'inverse']),('nested',[str(P/'0379/notation.py'),'encode','nested']),('compact',[str(P/'0379/notation.py'),'encode','compact'])]:
  out=T/'out';z=subprocess.run([sys.executable,'-B',*cmd,str(a),str(out)],capture_output=True,timeout=3);rows.append({'case':'duplicate-json','form':name,'exit':z.returncode,'stderr':z.stderr.decode(errors='backslashreplace'),'wrote':out.exists(),'match':z.returncode==2 and not out.exists()and '/definitions/main/sites/s' in z.stderr.decode(errors='replace')})
 # Order differs in valid graph with same shape and content.
 sources=['entry m\ndef m(p) root r\n a = literal one\n r = read m.p\nend\n','entry m\ndef m(p) root r\n r = read m.p\n a = literal one\nend\n']
 keys=[]
 # use graph-only to preserve deliberate unreachable site diagnostic shape; actual run test below valid differently ordered child tree.
 sources=['entry m\ndef m(p) root r\n a = read m.p\n b = literal one\n r = add(a,b)\nend\n','entry m\ndef m(p) root r\n r = add(a,b)\n b = literal one\n a = read m.p\nend\n']
 for i,s in enumerate(sources):
  a=T/'src';out=T/f'g{i}';mp=T/f'mp{i}';a.write_text(s)
  z=subprocess.run([sys.executable,'-B',str(P/'0374/notation.py'),'translate',str(a),str(out),str(mp),'--graph-only'],capture_output=True,timeout=3)
  b=out.read_bytes();r=json.loads(mp.read_bytes());g=json.loads(b);key=N.start(g,{'constants':{'one':1},'choices':{}},2,100,100)['start']
  keys.append([sha(b),r['canonical_content_sha256'],key,list(g['definitions']['m']['sites'])]);assert z.returncode==0 and r['graph_sha256']==sha(b)
 assert keys[0][0]!=keys[1][0]and keys[0][1]==keys[1][1]and keys[0][2]!=keys[1][2]
 # Tiny examples replay exact R0 public result/debit pairs and source occurrence.
 examples=[]
 for fn,i,w,c,outcome,paid in [('example.loom',2,100,100,3,[31,2]),('example.loom',2,3,100,{'axis':'work'},[3,0]),('loop-example.loom',1,200,100,0,[80,5]),('choice-example.loom',1,100,100,'verdict.1(1)',[5,2])]:
  g,mp,dat=N.parse((P/'0374'/fn).read_text());d=N.start(g,dat,i,w,c);rc,b,e=N.execute(d,exe,lock);r=N.locate(b,mp)
  examples.append({'file':fn,'grant':[w,c],'input':i,'run':r,'stdout_sha256':sha(b),'stderr_sha256':sha(e),'exit':rc,'match':rc==0 and not e and r['result']==outcome and r['price']==paid})
(P/'0374/R1-CLI-TESTS.json').write_text(json.dumps({'malformed':rows,'ordered_keys':keys,'examples':examples},ensure_ascii=True,indent=1)+'\n')
print('CLI malformed',sum(r['match']for r in rows),len(rows),'tiny examples',sum(r['match']for r in examples),len(examples),'order binding exact',flush=True)
assert all(r['match']for r in rows+examples)
