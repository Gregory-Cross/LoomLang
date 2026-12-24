from pathlib import Path
import sys, shutil
q=Path(sys.argv[1])
old=next((q/'inputs/dot-deliveries').glob('*0571*'))
e4=next((q/'inputs/dot-deliveries').glob('*0564*'))/'code'
out=q/'delivery/reader';out.mkdir(exist_ok=True)
for f in ['cutter.py','machine0553.py']:
 shutil.copyfile(old/f,out/f)
shutil.copyfile(e4/'e4math.py',out/'e4math.py')
def text(p):return p.read_text()
def rep(s,a,b):
 assert s.count(a)==1,a
 return s.replace(a,b)
def span(s,a,b):return s[s.index(a):s.index(b,s.index(a))]
r=text(old/'rule_reader.py'); e=text(e4/'reader.py')
r=rep(r,"('a3a-pair','a3b-pair')","('a3a-pair','a3b-pair','a4-pair')")
r=rep(r,"iv(17)=='3'","iv(17)==('4' if profile=='a4-pair' else '3')")
r=rep(r,"ANALYSIS RULES'.split()","ANALYSIS RULES MUL DIVMOD SHL SHR AND OR XOR'.split()")
r=rep(r,"  r=dict(occ=","  p.need(profile=='a4-pair' or op not in 'MUL DIVMOD SHL SHR AND OR XOR'.split(),'edition operation');r=dict(occ=")
r=rep(r,"'COMPARE':2,'GET':2","'COMPARE':2,**dict.fromkeys('MUL DIVMOD SHL SHR AND OR XOR'.split(),2),'GET':2")
r=rep(r," bodies={};pending=[]"," bodies={};groups={};pending=[]")
a=span(e,"  if name.startswith('group_'):", "  p.expect('(run *r)'")
# this span includes name check from e4
r=rep(r,span(r,"  p.expect('))');p.expect('m1_status'","  p.expect('(run *r)'"),span(e,"  p.expect('))');p.expect('m1_status'","  p.expect('(run *r)'"))
r=rep(r,"diagnostics=diagnostics,words=words","diagnostics=diagnostics,groups=groups,words=words")
r=rep(r,"rec=['P2-2',enc","rec=['P2-3' if m['profile']=='a4-pair' else 'P2-2',enc")
r=rep(r,"again=set();silent=set()","again=set();hand=set();silent=set()")
r=rep(r,"  tails(root)\n  for i in again:","   elif m['profile']=='a4-pair' and not top and r['op']=='CALL':hand.add(i)\n  tails(root)\n  for i in again|hand:")
r=rep(r,"   if i in again:","   if i in again|hand:")
r=rep(r,"    step('jump',i);add('goto body;');return","    if i in hand:add(f'if(!a1_hand(r,&f,{i},pass)) goto stop;return true;');plan.append(('hand',i))\n    else:step('jump',i);add('goto body;')\n    return")
r=rep(r,span(r,"    add(f'A1_GUARD(stack_call,fill();)","   else:\n    for j in reversed(ch)"),span(e,"    dest=next((g for g", "   else:\n    for j in reversed(ch)"))
r=rep(r," m['plans']=plans;return m",span(e," groupcalls=[i for", "\n\n"))
(out/'rule_reader.py').write_text(r)
p=text(e4/'printer.py'); op=text(old/'rule_printer.py')
p=rep(p,"  if self.m['profile'] in ('a3b-pair','a4-pair'):self.ctx['meaning_manifest']={'head_coverage':{},'possible_effects':[]}",span(op,"  if self.m['profile']=='a3b-pair':"," def paid(self,p):").rstrip().replace("self.m['profile']=='a3b-pair'","self.m['profile'] in ('a3b-pair','a4-pair')"))
p=rep(p,"   elif z['role']=='branch':","   elif z['role']=='rule':source=copy.deepcopy(m.heap.get(f['cells'][r['binding']])['rule_binding'])\n   elif z['role']=='branch':")
# rule printer has no difference elsewhere for rule-specific logic, all structure via kwargs
(out/'rule_printer.py').write_text(p)
m=text(old/'rule_machine.py'); em=text(e4/'machine.py')
m=rep(m,'import collections','import collections\nimport e4math')
m=rep(m,'  self.printer=Printer(self)',span(em,'  self.zero=next',' def holder').rstrip())
m=rep(m,"self.heap.formed>self.prefix","self.heap.formed>self.prefix*(3 if self.m['profile']=='a4-pair' else 1)")
m=rep(m,"def run_body(self,name,incoming=(),call_witness=None):","def run_body(self,name,incoming=(),call_witness=None,frame_call=None):")
print(span(m,"  self.frameid+=1;","  for k,"))
m=rep(m,"call=call_witness,","call=frame_call or call_witness,") if "call=call_witness," in m else rep(m,"call=call_witness)","call=frame_call or call_witness)")
m=rep(m,"    else:v,price=op_value",span(em,"    elif op in e4math.OPS:", "    else:v,price=op_value")+"    else:v,price=op_value")
m=rep(m,"       b=self.heap.alloc(v,slots);",span(em,"       if op=='DIVMOD':","       b=self.heap.alloc(v,slots);")+"       b=self.heap.alloc(v,slots);")
m=rep(m,"   elif a=='jump':",span(em,"   elif a=='hand':","   elif a=='jump':")+"   elif a=='jump':")
(out/'rule_machine.py').write_text(m)
