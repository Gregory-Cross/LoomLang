import panel,sys,collections,hashlib,json,traceback
q=panel.q;ed,rev=sys.argv[1:3];lo,hi=map(int,sys.argv[3:]);sys.path.insert(0,str(q/(ed+'-fixed' if rev=='after' else ed)/'compiler/m2/machine'));import a1_emit
for i,z in enumerate(panel.panel(ed)[lo:hi],lo):
 raw=z[-1];r={'id':str(i),'sha256':hashlib.sha256(raw).hexdigest()}
 try:s,o,_=a1_emit.prepare(raw,'ordinary');r.update(status='ACCEPT',subject_sha256=hashlib.sha256(s).hexdigest(),offer_sha256=hashlib.sha256(o).hexdigest())
 except ValueError as e:r.update(status='REFUSE',message=str(e)[:100])
 except Exception as e:
  f=traceback.extract_tb(e.__traceback__)[-1]
  r.update(status='CRASH',message=type(e).__name__+':'+str(e)[:100],location=f.name+':'+str(f.lineno))
 print(json.dumps(r,separators=(',',':')),flush=True)
