"""Stream checker with bound independent text relation, no native C execution."""
import sys, pathlib, json, hashlib, time, subprocess, tempfile, os, importlib.util, resource
q=pathlib.Path(sys.argv[1]).resolve()
sys.path[:0]=[str(q/'delivery/reader'),str(q/'tree/compiler/m2/machine')]
import rule_reader as reader,rule_machine as machine,rule_printer as printer,a1_emit
spec=importlib.util.spec_from_file_location('shelf',q/'tree/examples/run.py');shelf=importlib.util.module_from_spec(spec);spec.loader.exec_module(shelf)
sha=lambda b:hashlib.sha256(b).hexdigest()
CAP=512*1024*1024
def get(k,i,edition):
 p=next((q/'tree/examples').glob(k+'*/program.json'));kind=next(c['kind'] for c in json.loads((q/'tree/examples/catalogue.json').read_bytes()) if c['name'].startswith(k+'-'))
 if edition=='4':p=next((q/'inputs/dot-deliveries').glob('*0568*'))/'programs'/f'{k}.json'
 t=json.loads(p.read_bytes()); inp=p.parent/f'input-{i}.json' if edition=='3' else next((q/'tree/examples').glob(k+'*/input-'+i+'.json'))
 x=json.loads(inp.read_bytes());d,b,c=shelf.make_start(t,kind,x)
 if edition=='4':d['context']['descriptors']['profile']='a4-pair';b=shelf.raw(d)
 return d,b,c
def difference(x,y,p=''):
 if type(x)!=type(y):return p+' type'
 if type(x)==dict:
  for k in sorted(set(x)|set(y)):
   if k not in x or k not in y:return p+'/'+k+' presence'
   z=difference(x[k],y[k],p+'/'+k)
   if z:return z
 elif type(x)==list:
  if len(x)!=len(y):return p+' length'
  for i,(a,b) in enumerate(zip(x,y)):
   z=difference(a,b,p+'/'+str(i))
   if z:return z
 elif x!=y:return p+' value'
class Stream:
 def __init__(self,stdout,obs):
  self.stdout=stdout;self.obs=obs;self.ph=hashlib.sha256();self.rh=hashlib.sha256();self.pb=self.rb=self.pl=self.rl=0;self.first=None;self.stop=None;self.last=None
 def read(self):
  line=self.stdout.readline(CAP-self.rb+1)
  if line:
   self.rb+=len(line);self.rl+=1;self.rh.update(line)
   if self.rb>CAP:raise ValueError('actual stream cap')
   self.last=json.loads(line)
  return line
 def emit(self,line):
  self.pb+=len(line);self.pl+=1;self.ph.update(line)
  if self.pb>CAP:raise ValueError('prediction stream cap')
  a=self.read()
  if line!=a and self.first is None:
   self.first=[self.pl,(difference(json.loads(line),json.loads(a)) or 'serialization') if a else 'actual EOF']
 def append(self,x):
  if 'stop'in x.get('terminal',{}):self.stop=x
  self.emit(printer.canon(dict(x,observer=self.obs)))
 def __reversed__(self):return iter([self.stop] if self.stop else [])
 def __iter__(self):return iter(())
def run(k,i,ed,obs):
 begin=time.monotonic();d,b,claim=get(k,i,ed);r=dict(program=k,input=i,edition=ed,observer=obs,start_sha=sha(b),claim=claim);ma=None
 try:
  c,_=a1_emit.emit(b,'production');r.update(C_sha=sha(c),C_bytes=len(c))
  m=reader.read(c,d);r['parse']='YES'
  # Do not retain the source AST in machine, only validated C-derived formal names.
  # Ruled logic needs same formals and heads already validated; no source operation evaluation.
  ma=machine.Machine(m,d,limit=float('inf'))
 except Exception as e:r.update(parse=r.get('parse','NO'),reason=type(e).__name__+': '+str(e)[:160])
 with tempfile.TemporaryFile() as inp,tempfile.TemporaryFile() as err:
  inp.write(b);inp.seek(0)
  p=subprocess.Popen(['timeout','--kill-after=2s','115',str(q/'build/evaluator'),d['batch']+'/'+d['start'],obs,'program-stdin',str(len(b))],stdin=inp,stdout=subprocess.PIPE,stderr=err)
  s=Stream(p.stdout,obs)
  try:
   if ma is not None:
    ma.printer.lines=s
    try:
     _,end,sample,n=ma.run();s.emit(ma.printer.render(obs,end,sample));r.update(steps=n,prediction_end=end,model_complete=True)
    except Exception as e:r.update(reason=type(e).__name__+': '+str(e)[:160],steps=ma.steps,model_complete=False)
   while s.read():pass
  except Exception as e:r['reason']=type(e).__name__+': '+str(e)[:160];p.terminate()
  finally:p.stdout.close();r['exit']=p.wait(timeout=5)
  err.seek(0);eb=err.read(4096)
  r.update(actual_sha=s.rh.hexdigest(),actual_bytes=s.rb,actual_lines=s.rl,pred_sha=s.ph.hexdigest(),pred_bytes=s.pb,pred_lines=s.pl,first_difference=s.first,stderr_bytes=len(eb),actual_end=(s.last or {}).get('projection',{}).get('result'))
  r['exact']=r.get('model_complete',False) and r['exit']==0 and not eb and s.last.get('kind')=='public-projection' and s.pb==s.rb and s.ph.digest()==s.rh.digest() and s.first is None
 r['seconds']=round(time.monotonic()-begin,6)
 return r
if __name__=='__main__':print(json.dumps(run(*sys.argv[2:6]),ensure_ascii=False),flush=True)
