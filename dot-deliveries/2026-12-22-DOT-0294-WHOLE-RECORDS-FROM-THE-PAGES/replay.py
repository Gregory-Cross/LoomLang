"""Cross-check the two derivations and produce noncanonical JSONL worksheets."""
import json,pathlib,hashlib,collections
import ledger_a,ledger_b
P=pathlib.Path(__file__).parent
def js(x):return json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(',',':'))
def leaves(a,b,p=''):
 if isinstance(a,dict) and isinstance(b,dict):
  if set(a)!=set(b):yield p+' [keys]',sorted(a),sorted(b)
  for k in a.keys()&b.keys():yield from leaves(a[k],b[k],p+'/'+k)
 elif isinstance(a,list) and isinstance(b,list):
  if len(a)!=len(b):yield p+' [length]',len(a),len(b)
  for i,(x,y) in enumerate(zip(a,b)):yield from leaves(x,y,p+'/'+str(i))
 else:yield p,a,b
def compare(a,b):
 out=[];n=0
 for p,x,y in leaves(a,b):
  n+=1
  if x!=y:out.append((p,x,y))
 return n,out
def name(x):
 if x is None:return None
 if x=='Z':return ['canonical','natural-zero']
 if x=='N':return ['builtin','none']
 if x=='E':return ['builtin','empty-tuple']
 if x.startswith('#'):return ['formed',int(x[1:])]
 return x
# Expand projection's logical reference traversals, independent of value printing.
def access_walk(model,value,argument=None):
 d=model.header(value);d['role']='header'
 if argument is not None:d['failure_argument']=argument
 out=[d]
 if type(value) is int:
  # Exact mathematical digits; physical accessor granularity/order not supplied by E3's REF quotations.
  d={"role":"natural-content","reference":model.refwire(model.named(value)),"digits_low_first":format(value,'b')[::-1],"actual_wire":"OPEN"}
  if argument is not None:d["failure_argument"]=argument
  out.append(d)
 else:
  children=value[1] if value[0]=='tuple' else [value[3]]
  for j,child in enumerate(children,1):
   d={"role":"slot","reference":model.refwire(model.named(value)),"position":j,"child_reference":model.refwire(model.named(child))}
   if argument is not None:d["failure_argument"]=argument
   out.append(d);out+=access_walk(model,child,argument)
 return out
def position_names(x,path=''):
 """Conservative alias name-change map; precise for declared formation-hit interpretation, otherwise conditional.
 Every exact formed array, and values at reference-bearing paths may change if naming of hits changes.
 """
 if isinstance(x,list):
  if len(x)==2 and x[0] in ('formed','canonical','builtin'):yield path,'formed-or-reserved-name';return
  for i,v in enumerate(x):yield from position_names(v,path+'/'+str(i))
 elif isinstance(x,dict):
  for k,v in x.items():
   p=path+'/'+k
   if k in ('reference','child_reference','result_reference','payload_read','input') and v is not None:
    yield p,'logical reference; may denote a formed hit or admitted name'
   elif k in ('operands','stage_slots','arguments','bindings','subject','value','result') and path.endswith('/facts'):
    if v is not None:yield p,'reference-bearing member (not printed projection content)'
   elif k in ('stage_slots','operands'):
    yield p,'container of logical references'
   else:yield from position_names(v,p)
D=[json.loads(s) for s in (P/"DOCUMENTS.jsonl").read_text().splitlines()]
assert len(D)==12
coverage=collections.Counter();totals=[];all_diffs=[];total_leaf=0;all_refs=[]
for i,d in enumerate(D,1):
 a,at=ledger_a.derive(i);model=ledger_b.Model(d);b,bt,details=model.run()
 n,diff=compare([a,at],[b,bt]);total_leaf+=n
 if diff:all_diffs.append({"case":i,"differences":diff})
 print("A%02d shared-leaves=%d differences=%d"%(i,n,len(diff)))
 if diff:
  for path,x,y in diff[:20]:print(path,repr(x),repr(y))
 # Build worksheet name forms and public envelope.
 context=dict(d['context'],offered=d['offered'],selection=d['selection'],choices=model.choices(),entry="d",grant=d["grant"],admitted_input=name("x"),canonical_zero=name("Z"))
 if d['context']['descriptors']['profile']=='a3b-pair':
  cov={f:"all-variable-head" if any(all(p[0]=='var' for p in r["patterns"]) for r in body["rules"]) else "coverage-unestablished" for f,body in model.defs.items() if 'rules' in body}
  context["meaning_manifest"]={"head_coverage":cov,"possible_effects":["unmatched-call"] if "coverage-unestablished" in cov.values() else []}
 common={"batch":d["batch"],"start":d["start"],"observer":"ordinary"}
 rows=[]
 if i==12:
  rows.append(dict(common,kind="pre-entry",report={"category":"configuration","cause":"missing-required-grant","detail":"missing-required-grant","phase":"pre-entry","subject":{"kind":"program","program":"P12"},"locus":{"kind":"export","export":"b"}}))
 else:
  for row,detail in zip(b,details):
   facts=copyrow=dict(row)
   if 'row' in row:
    coverage[(row["row"],row["status"])]+=1
    facts["operands"]=[name(x) for x in row["operands"]]
    facts["result"]=name(row["result"])
    if row['row']=='tuple.form':
     parts=[x['contribution'] for x in detail['ready']]
     detail["price_parts"]={"h":parts,"s":sum(parts),"j":len(parts),"constant":1}
    if row['row']=='case.form':detail["price_parts"]={"h":detail['ready'][0]['contribution'],"constant":2,"construction":2}
    if row['row'].endswith("wrong-kind") or row['row'].startswith("get."):
     # Header contribution values (kind + validated width) are enough.
     headers=detail.get("quote_headers",[])
     detail["price_parts"]={"contributions":[x.get('width',1) for x in headers],"constant":1,"construction":0}
    if row['row']=='length.tuple':
     j=detail['quote_headers'][0]['arity']; p=ledger_b.width(j)
     detail["price_parts"]={"arity":j,"bits_arity":p,"constant":1}
    if row['row'] in ('top.entry','local.read','literal.read','call.ordinary'):detail["price_parts"]={"constant":1,"construction":0}
    rows.append(dict(common,kind="private-event",start_context=context,wire_members="OPEN",facts=facts,evidence_model=detail,terminal_wire="OPEN"))
   else:
    facts={**row}
    for k in ('subject','value'):
     if k in facts:facts[k]=name(facts[k])
    if "arguments" in facts:facts["arguments"]=[name(x) for x in facts["arguments"]]
    if "bindings" in facts:facts["bindings"]={k:name(v) for k,v in facts["bindings"].items()}
    coverage[(row["structure"],"reached")]+=1
    rows.append(dict(common,kind="private-structure",wire_members="OPEN",start_context=context,facts=facts,evidence_model=detail))
  accesses=[]
  if "result" in bt:
   last=next(r for r in reversed(b) if r.get('row'))
   logicalref=last['result']
   if logicalref is not None:
    val=next(v for v,r in model.idx.items() if r==logicalref);accesses=access_walk(model,val)
  elif "failure" in bt:accesses=access_walk(model,2,1)
  projection={"public_actions":[],"later_readable_state":{}}
  projection.update(bt)
  rows.append(dict(common,kind="public-projection",wire_members="OPEN",projection=projection,private_projection_accesses={"logical_traversal":accesses,"exact_wire":"OPEN"}))
 for j,row in enumerate(rows,1):
  all_refs.extend(dict(case=i,line=j,path=p,reason=r) for p,r in position_names(row) if p)
 (P/f"RECORD-A{i:02}.jsonl").write_text(''.join(js(r)+'\n' for r in rows),encoding='utf8')
 totals.append({"case":i,"line_count":len(rows),"price_events":sum('row' in r for r in b),"structures":sum('structure' in r for r in b),"normalized_result":bt,"paid":model.spent,"remaining":[model.w,model.c],"shared_leaves":n,"differences":len(diff),"max_logical_depth":model.depthmax})
(P/"DERIVATION-COMPARISON.json").write_text(js({"compared_shared_leaves":total_leaf,"differences":all_diffs,"cases":totals,"coverage":[[k,s,n] for (k,s),n in sorted(coverage.items())]})+'\n',encoding='utf8')
(P/"NAME-SENSITIVITY.jsonl").write_text(''.join(js(x)+'\n' for x in all_refs),encoding='utf8')
print("TOTAL",total_leaf,"leaves;",len(all_diffs),"differing cases;",len(all_refs),"reference candidate paths")
assert not all_diffs
