"""Bounded static compiler correspondence controls; never compile mutated C."""
import pathlib,sys,json,hashlib,importlib.util,re,collections,time
q=pathlib.Path(sys.argv[1]).resolve();sys.path[:0]=[str(q/'delivery/checker'),str(q/'tree/compiler/m2/machine'),str(q/'delivery')]
import checker,a1_emit,cutter
spec=importlib.util.spec_from_file_location('ep',q/'delivery/extra-panel.py');ep=importlib.util.module_from_spec(spec);spec.loader.exec_module(ep)
ops=['MUL','DIVMOD','SHL','SHR','AND','OR','XOR']
def changes(c):
 # Restrict to lexical/semantic metadata and harmless labels.
 words,_=cutter.cut(c);w=[x.value.decode() for x in words];spans={}
 def add(i,v,cat):
  if w[i]!=v:spans.setdefault(cat,[]).append((i,v))
 lines=collections.defaultdict(list)
 for i,x in enumerate(words):lines[x.line].append(i)
 in_nodes=False
 for ix in lines.values():
  ts=[w[i] for i in ix];t=' '.join(ts)
  if t.startswith('static const node nodes'):in_nodes=True;continue
  if in_nodes and ts==['}',';']:in_nodes=False
  if in_nodes:
   for i in ix:
    if w[i] in ops:add(i,ops[(ops.index(w[i])+1)%len(ops)],'new-op-'+w[i])
   quoted=[i for i in ix if w[i].startswith('"')]
   # Change literal/occ/name text only, preserving quoted token.
   if len(quoted)>=3:add(quoted[0],'"changedlabel"','node-occurrence')
   for i in quoted:
    if w[i] in ('"zero"','"one"','"y"'):add(i,'"changedlabel"','literal-name')
  elif t.startswith('static const image program'):
   quoted=[i for i in ix if w[i].startswith('"')]
   if len(quoted)>=4:
    add(quoted[2],'"changedentry"','image-entry');add(quoted[3],'"changedbinder"','image-binder')
  elif t.startswith('static const char * const formals_'):
   for i in ix:
    if w[i].startswith('"'):add(i,'"changedformal"','formal-name')
  elif t.startswith('static const arm arms_'):
   for i in ix:
    if w[i].startswith('"'):add(i,'"changedarm"','arm-binder-name')
  elif t.startswith('static const pattern heads_'):
   for i in ix:
    if w[i].startswith('"'):add(i,'"changedhead"','head-binder-name')
  elif t.startswith('static __attribute__') and any(x.startswith('group_') for x in ts):
   for i in ix:
    if w[i].startswith('group_'):add(i,'group_label','driver-name')
  elif t.startswith('cell pass [') and ts[-1]==';':
   # Only uninitialized group pass array, increased capacity.
   if len(ts)==6 and ts[3].isdigit():add(ix[3],str(int(ts[3])+1),'driver-room')
  elif t.startswith('if ( i ==') and any('empty ' in x or 'full destination ' in x for x in ts):
   for i in ix:
    if w[i].startswith('"'):add(i,'"changeddiagnostic"','diagnostic-name')
 def render(xs):
  out=c
  for i,v in sorted(xs,reverse=True):
   at=words[i].at;out=out[:at]+v.encode()+out[at+len(words[i].value):]
  return out
 for k,xs in sorted(spans.items()):
  # every op occurrence, up to eight positions per other family
  for a in xs if k.startswith('new-op') else xs[:8]:
   yield k+'-single',render([a]),False
  if len(xs)>1:yield k+'-pair',render(xs[:2]),False
 if spans.get('image-entry') and spans.get('image-binder'):
  yield 'image-two-names',render([spans['image-entry'][0],spans['image-binder'][0]]),False
 # Trivia outside preprocessing directives; exact benign equivalent text.
 yield 'whitespace-control',c.replace(b'static const node nodes',b'\nstatic const node nodes',1),True
if __name__=='__main__':
 for name,d in ep.docs():
  raw=(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n').encode();c,_=a1_emit.emit(raw,'production');m,why=checker.relation(c,d)
  if m is None:print(json.dumps(dict(name=name,healthy=False,reason=why)),flush=True);continue
  for j,(kind,changed,due) in enumerate(changes(c)):
   assert changed!=c
   m,e=checker.relation(changed,d)
   print(json.dumps(dict(name=name,n=j,kind=kind,sha=hashlib.sha256(changed).hexdigest(),expect=due,yes=m is not None,reason=e)),flush=True)
