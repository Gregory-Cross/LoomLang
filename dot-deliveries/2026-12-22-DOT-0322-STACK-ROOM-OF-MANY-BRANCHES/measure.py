"""Native frame measurements on both pinned source bundles; no child execution."""
from pathlib import Path as P
import sys,json,re,subprocess,time,hashlib,fcntl,contextlib
FLAGS=['-std=c11','-O0','-fno-inline','-fno-lto','-Wall','-Wextra','-Werror']
GEN=re.compile(r'root|definition_\d+|fill')
ROW=re.compile(r'[^\t]*:\d+:\d+:(\w+)\t(\d+)\t([\w,]+)')
def append(p,r):
    with p.open('a') as f:f.write(json.dumps(r,separators=(',',':'),ensure_ascii=False)+'\n')
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
@contextlib.contextmanager
def locked(p):
    with p.open('a') as f:fcntl.flock(f,fcntl.LOCK_EX);yield
def parse_su(text):
    found={}
    for line in text.splitlines():
        m=ROW.fullmatch(line)
        if not m or m[1] in found:raise ValueError('unexpected GCC stack report line '+line[:200])
        found[m[1]]={'bytes':int(m[2]),'kind':m[3]}
    return found
def asm_frames(text,names):
    """Independent lower bound from actual constant stack-decreasing instructions;
    not a claim about dynamic stack, the C runtime or Windows ABI."""
    out={}
    for n in names:
        m=re.search(r'^'+re.escape(n)+r':\s*\n(.*?)^\s*\.size\s+'+re.escape(n)+r'\s*,',text,re.M|re.S)
        if not m:out[n]={'status':'not found'};continue
        lines=m.group(1).splitlines();total=8;decreases=[];unusual=[];started=False
        for ln in lines:
            s=ln.strip()
            if not s or s.startswith('.') or s.endswith(':'):continue
            # first stack allocations before initial ordinary stores
            if re.fullmatch(r'pushq\s+%[a-z0-9]+',s):
                if started:unusual.append(s)
                else:total+=8;decreases.append(s)
            elif (q:=re.fullmatch(r'subq\s+\$(\d+),\s*%rsp',s)):
                if started:unusual.append(s)
                else:total+=int(q[1]);decreases.append(s)
            elif re.fullmatch(r'movq\s+%rsp,\s*%rbp',s):pass
            elif re.match(r'(andq|leaq|subq|addq|movq)\s+.*,%rsp$',s) and not s.startswith('addq'):
                if s!='movq\t%rbp, %rsp' and s!='movq %rbp, %rsp':unusual.append(s)
            elif s.startswith('endbr64'):pass
            else:started=True
        out[n]=dict(entry_return_addr=8,prologue_bytes=total,decreases=decreases,unusual=unusual,status='constant prologue lower bound' if not unusual else 'partial prologue; additional adjustment')
    return out
def command(argv,cwd,end,log):
    remain=end-time.monotonic()
    if remain<.4:return None
    t=time.monotonic()
    try:p=subprocess.run(argv,cwd=cwd,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=remain-.1)
    except subprocess.TimeoutExpired:
        append(log,dict(argv=argv,exit=124,seconds=time.monotonic()-t,reason='shared batch deadline; incomplete'))
        return None
    row=dict(argv=argv,exit=p.returncode,seconds=time.monotonic()-t,stderr=p.stderr.decode(errors='replace')[-8000:],stdout=p.stdout.decode(errors='replace')[-4000:])
    append(log,row);return row
def one(v,r,d,inc,bl,end):
    row=dict(version=v,design=r['design'],family=r['family'],size=r['size'])
    if not r.get('emitted'):
        row.update(measured=False,reason='emitter refusal: '+r.get('error',''));return row
    argv=['gcc',*FLAGS,'-isystem',str(inc),'-I','.','-fstack-usage','-S','program.c','-o','program.s']
    res=command(argv,d,end,bl)
    if res is None:return None
    row['gcc']=dict(exit=res['exit'],seconds=res['seconds'],stderr=res['stderr'])
    if res['exit']!=0:row.update(measured=False,reason='gcc refusal')
    else:
        try:
            su=(d/'program.su').read_text();asm=(d/'program.s').read_text()
            allrows=parse_su(su);frames={n:x for n,x in allrows.items() if GEN.fullmatch(n)}
            assert 'root' in frames and all(x['kind']=='static' and x['bytes']>0 for x in frames.values())
            assert set(frames)==set(r['calls'])
            own=asm_frames(asm,frames)
            row.update(measured=True,frames=frames,all_su=allrows,su_sha256=digest(d/'program.su'),assembly_sha256=digest(d/'program.s'),assembly_prologue=own,program_sha256=digest(d/'program.c'),entry_cells=r.get('entry_cells'))
        except Exception as e:row.update(measured=False,reason=str(e)[:1500])
    return row

def main():
    work,inc,lock=map(lambda q:P(q).resolve(),sys.argv[1:])
    queue=[]
    for version in ('old','new'):
        p=work/('emitted-'+version);rows=[json.loads(l) for l in (p/'EMIT.jsonl').read_text().splitlines()]
        for r in rows:queue.append((version,r,p/r['design']))
    log=work/'MEASURE.jsonl';bl=work/'MEASURE-BUILD.jsonl'
    completed={(r['version'],r['design']) for r in map(json.loads,log.read_text().splitlines())} if log.exists() else set()
    todo=[x for x in queue if (x[0],x[1]['design']) not in completed]
    i=0;dedicated=bool(todo and todo[0][0]=='old' and todo[0][1]['design']=='flat-1000')
    while i<len(todo):
        if (work/'STOP_AFTER_GROUP').exists():break
        before=i
        with locked(lock):
            begin=time.monotonic()
            if dedicated:
                v,r,d=todo[i]
                row=one(v,r,d,inc,bl,begin+30.0)
                if row is None:row=dict(version=v,design=r['design'],family=r['family'],size=r['size'],measured=False,reason='dedicated GCC -S timeout 30s; NOT MEASURED')
                row['dedicated_compile']=True;append(log,row);i+=1;dedicated=False
            else:
                end=begin+4.6
                while i<len(todo) and time.monotonic()<end-.3:
                    v,r,d=todo[i]
                    row=one(v,r,d,inc,bl,end)
                    if row is None:break
                    append(log,row);i+=1
                    if (work/'STOP_AFTER_GROUP').exists():break
                if i==before:dedicated=True
            active=time.monotonic()-begin
        print('frame group',i-before,'of remaining',i,'/',len(todo),'active',round(active,3),flush=True)
    print('measure completed',len(completed)+i,'/',len(queue),flush=True)
if __name__=='__main__':main()
