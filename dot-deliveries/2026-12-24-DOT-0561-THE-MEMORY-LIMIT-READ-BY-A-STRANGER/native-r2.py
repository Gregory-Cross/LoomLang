"""E3 Linux trial: own new starts, canonical bound emitter and runtime."""
import sys,pathlib,json,hashlib,tempfile,subprocess,resource,time,os
from compare import Translate,Model
from count import nat,case
Q=pathlib.Path(sys.argv[1]).resolve()
root=Q/'inputs/compiler/m2'
sys.path[:0]=[str(root/'machine'),str(root/'development')]
import a1_bundle,a1_emit
class Canon(Translate):
    def val(self,v):
        provisional=super().val(v)
        rec=self.pool[provisional]
        for k,x in self.pool.items():
            if k!=provisional and x==rec:
                del self.pool[provisional];return k
        return provisional
def start(i):
    group=i//5;n=i%5;x=('v','x');size=[8,64,512,4096,16384][n]
    defs={'main':(['x'],x)}
    v=nat((1<<size)-1)
    if group==1:
        v=nat(7);body=x
        for j in range([1,3,5,8,10][n]):
            name='t'+str(j);body=('let',name,body,('tuple',('v',name),('v',name)))
        defs['main']=(['x'],body)
    elif group==2:
        v=nat(7);body=('call','i',x);defs['i']=(['y'],('v','y'))
        for j in range([1,4,12,24,40][n]):body=('let','a'+str(j),('tuple',x),body)
        defs['main']=(['x'],body)
    elif group==3:
        v=nat(7)
        for j in range([1,4,16,32,80][n]):v=case('option',2,1,v)
        defs['main']=(['x'],('call','loop',x,x))
        defs['loop']=(['$a','$b'],('call','loop',('v','v'),('tuple',('v','v'))))
    m=Model(defs);m.start([v])
    d=Canon().document(defs,v,10**12);d.pop('admissions');pl=d['pool']
    # input is allocated first, before definition literals
    tr=Canon();d=tr.document(defs,v,10**12);d['grant'].pop('L')
    d['context']={'admission':'A','admission_map':'M','build':'B','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':'P','schedule':'no-external-interruption','scope':'serial-root'}
    d.update(batch='Dot',start=f'memory-{i}',selection=['main',d['program']['definitions']['main']['root'],1],builtin_pool=[])
    return m.peak,d
def main(i):
    L,d=start(i);raw=a1_emit.written(d);where=root/'editions/E3/tests/linux'
    out={'i':i,'group':i//5,'largest':L,'start_sha':hashlib.sha256(raw).hexdigest()}
    try:
      src,meta=a1_bundle.bundle(raw,'production',None,0)
      wire=a1_emit.prepare(raw,'ordinary')[1]
      with tempfile.TemporaryDirectory(dir=Q) as tmp:
        t=pathlib.Path(tmp)
        for p,b in src.items(): (t/p).write_bytes(b)
        cc=['gcc','-O0','-std=c11','-fno-inline','-fno-lto','-Wall','-Wextra','-Werror','-isystem',str(where),*map(str,t.glob('*.c')),'-o',str(t/'program')]
        b=subprocess.run(cc,capture_output=True,timeout=45)
        if b.returncode:raise RuntimeError('gcc: '+b.stderr.decode()[-500:])
        out['binary_sha']=hashlib.sha256((t/'program').read_bytes()).hexdigest()
        with tempfile.TemporaryFile() as ready,tempfile.TemporaryFile() as live,tempfile.TemporaryFile() as tm:
          env={'LOOM_M1_READY':str(ready.fileno()),'LOOM_M2_LIVE':str(live.fileno()),'LOOM_M2_CHALLENGE':'00112233445566778899aabbccddeeff'}
          a=time.monotonic()
          # Capture stdout in memory only; sizes <= a few MB by panel design. RSS from isolated time child.
          with tempfile.TemporaryFile() as inp,tempfile.TemporaryFile() as stdout,tempfile.TemporaryFile() as stderr:
            inp.write(wire);inp.seek(0)
            p=subprocess.Popen([str(t/'program')],stdin=inp,stdout=stdout,stderr=stderr,env=env,pass_fds=(ready.fileno(),live.fileno()))
            while True:
              pid,status,ru=os.wait4(p.pid,os.WNOHANG)
              if pid:break
              if time.monotonic()-a>20:
                p.kill();pid,status,ru=os.wait4(p.pid,0);p.returncode=os.waitstatus_to_exitcode(status);raise TimeoutError("own child exceeded 20s")
              time.sleep(.001)
            p.returncode=os.waitstatus_to_exitcode(status);stdout.seek(0);stderr.seek(0)
            rawout=stdout.read();err=stderr.read()
          out.update(exit=p.returncode,rss_kib=ru.ru_maxrss,seconds=round(time.monotonic()-a,6),stdout_sha=hashlib.sha256(rawout).hexdigest(),stdout_bytes=len(rawout),stderr_bytes=len(err))
          ready.seek(0);live.seek(0);out['ready_bytes']=len(ready.read())
          r=json.load(live);out['closed']=r['blocks_allocated']==r['blocks_freed'] and r['owners_acquired']==r['owners_released'] and r['evidence']=='ok'
          out['terminal_kind']=json.loads(rawout.splitlines()[-1])['kind'] if rawout else None
    except Exception as e:out.update(status='NOT RUN or incomplete',reason=str(e)[-450:].replace(str(Q),'q0561'))
    print(json.dumps(out))
if __name__=='__main__':main(int(sys.argv[2]))
