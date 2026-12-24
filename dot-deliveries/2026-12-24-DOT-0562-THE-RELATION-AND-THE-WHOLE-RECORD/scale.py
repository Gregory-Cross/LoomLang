"""100,000 paid-tail scale test; online SHA only, no raw event file."""
import sys,pathlib,json,time,hashlib,subprocess,threading,resource,signal
import reader,static_plus,machine,printer,panel0553
q=pathlib.Path(sys.argv[1]);ev=pathlib.Path(sys.argv[2]);assert hashlib.sha256(ev.read_bytes()).hexdigest()=='eea5f67072f0fefebd120d7839e8237c3714d56078f7d3474d95b33f7adcc840'
d=dict(batch='scale',start='tail100k',context=dict(admission='A0',admission_map='M0',build='B0',descriptors=dict(canonical='K0',hash='H0',profile='a3a-pair'),export='b',program='P0',schedule='no-external-interruption',scope='serial-root'),pool={'u':1},admissions={'h':'u'},offered=['h'],grant={'W':100000,'C':0},declarations=[],selection=['d','call',1],builtin_pool=[],program=dict(entry='d',definitions={'d':dict(parameters=['p'],root='call',sites={'arg':['local','d.p'],'call':['call','d',['arg']]})}));raw=(json.dumps(d,separators=(',',':'))+'\n').encode();b=panel0553.a1_emit.emit(raw,'production')[0];m=static_plus.check(reader.read(b,d),d)
class Sink:
 def __init__(self):self.sha={o:hashlib.sha256() for o in ('ordinary','linked-exact')};self.n={o:0 for o in self.sha};self.lines=0;self.last=None
 def append(self,x):
  self.last=x;self.lines+=1
  for o in self.sha:
   b=printer.canon(dict(x,observer=o));self.sha[o].update(b);self.n[o]+=len(b)
 def __getitem__(self,k):
  if k==-1 and self.last is not None:return self.last
  raise IndexError
ma=machine.Machine(m,d,limit=900000);sink=Sink();ma.printer.lines=sink;t=time.monotonic();_,end,sample,steps=ma.run();ma.printer.lines=[]
for o in sink.sha:
 b=ma.printer.render(o,end,sample);sink.sha[o].update(b);sink.n[o]+=len(b)
print('MODEL',ma.prefix,'paid, macro boundaries',steps,'lines',sink.lines+1,'time',round(time.monotonic()-t,3),'text bytes',len(b), 'peak',ma.peaks,flush=True)
for o in sink.sha:
 expect=sink.sha[o].hexdigest();n=sink.n[o];t=time.monotonic();p=subprocess.Popen([str(ev.resolve()),'scale/tail100k',o,'program-stdin',str(len(raw))],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,start_new_session=True);p.stdin.write(raw);p.stdin.close();hh=hashlib.sha256();tot=0;lines=0;timed=[False]
 def timeout():
  timed[0]=True
  try:p.kill()
  except ProcessLookupError:pass
 timer=threading.Timer(100,timeout);timer.start()
 try:
  for c in iter(lambda:p.stdout.read(1<<20),b''):hh.update(c);tot+=len(c);lines+=c.count(b'\n')
  rc=p.wait()
 finally:timer.cancel()
 print(o,'exit',rc,'timeout',timed[0],'bytes',tot,'lines',lines,'expected bytes',n,'equal',not timed[0] and rc==0 and tot==n and hh.hexdigest()==expect,'actual sha',hh.hexdigest(),'expected sha',expect,'time',round(time.monotonic()-t,3),flush=True)
