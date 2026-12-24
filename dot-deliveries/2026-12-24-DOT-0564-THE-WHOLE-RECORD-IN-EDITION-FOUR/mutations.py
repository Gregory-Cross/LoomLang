"""30 frozen source/text disagreement controls. Use same bound source document."""
import sys,pathlib,json,re,hashlib
q=pathlib.Path(sys.argv[1]);sys.path.insert(0,str(q/'delivery/code'))
import reader,static_plus,machine
h=lambda b:hashlib.sha256(b).hexdigest()
rows=[]
for i in range(10):
 p=q/'panel'/f'p{i}';d=json.loads(p.with_suffix('.json').read_bytes());b=p.with_suffix('.c').read_bytes()
 m=static_plus.check(reader.read(b,d),d);ma=machine.Machine(m,d);_,end,sample,_=ma.run()
 expected=ma.printer.render('ordinary',end,sample)
 row=next((j for j,r in enumerate(m['rows']) if r['occ']=='p0'))
 r=m['rows'][row];op=r['op'];a,z=r['children'];other='XOR' if op!='XOR' else 'AND'
 # A wrong operator, swapped operands within its node, omitted release after its Commit.
 text=b.decode()
 variants=[('operator',text.replace(f',NULL,{op},0,0,',f',NULL,{other},0,0,',1)),
 ('argument-order',text.replace(f'args_{row}[]={{'+str(a)+','+str(z)+'};',f'args_{row}[]={{'+str(z)+','+str(a)+'};',1)),
 ('release-omitted',text.replace(f'if(!a1_release(r,&f,{m["rows"][z]["dest"]},false)) return M1_INVALID;','',1))]
 for k,t in variants:
  raw=t.encode();assert raw!=b,(i,k)
  out=dict(i=i,operator=op,fault=k,original=h(b),mutation=h(raw),pred=h(expected))
  try:
   m2=static_plus.check(reader.read(raw,d),d);a2=machine.Machine(m2,d);_,en,sa,_=a2.run();got=a2.printer.render('ordinary',en,sa)
   out['disposition']='record-difference' if got!=expected else 'ACCEPTED-UNCHANGED';out['mutated_record']=h(got)
  except Exception as ex:out.update(disposition='REFUSED',reason=str(ex)[:110])
  rows.append(out)
print(json.dumps(rows,indent=2))
