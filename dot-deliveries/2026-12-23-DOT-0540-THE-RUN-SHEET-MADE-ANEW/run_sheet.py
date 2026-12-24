#!/usr/bin/env python3
"""Capture/check one NEW generation. For E3/E4 counted starts; no offer conversion.
run_sheet.py run NEW_FOLDER START OBSERVER [--script FILE] -- PROGRAM ARGS...
run_sheet.py check FOLDER [--script FILE] [-- PROGRAM ARGS...]
PROGRAM is the actual executable; script mode inserts FILE immediately after it.
{key}, {observer}, {bytes} are substituted in ARGS only."""
import hashlib,json,os,pathlib,re,shutil,subprocess,sys,tempfile,threading,time,signal
P=pathlib.Path
if hasattr(sys,'set_int_max_str_digits'):sys.set_int_max_str_digits(0)
OBS=('ordinary','linked-exact')
MAX_START=8_000_000;MAX_LINE=32_000_000;CHUNK=1<<20
class Bad(ValueError):pass
def need(ok,msg):
    if not ok:raise Bad(msg)
def pairs(items):
    d={}
    for k,v in items:need(k not in d,'repeated member');d[k]=v
    return d
def bad_number(x):raise Bad('non-natural JSON number')
def natural(n):return type(n) is int and n>=0
def text(x):return type(x) is str
def pair(x):return type(x) is list and len(x)==2 and all(map(natural,x))
def obj(x):return type(x) is dict
def wire(x):return (json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)+'\n').encode('utf-8')
def parse(b):
    return json.loads(b.decode('utf-8','strict'),object_pairs_hook=pairs,parse_float=bad_number,parse_constant=bad_number)
def canon(b):
    need(b.endswith(b'\n') and b'\r' not in b,'line must have canonical LF')
    x=parse(b)
    def scalars(v):
        if type(v) is dict:
            for k,z in v.items():scalars(k);scalars(z)
        elif type(v) is list:
            for z in v:scalars(z)
        elif text(v):need(all(ord(c)>=32 for c in v),'control character in text')
        else:need(v is None or type(v) is bool or natural(v),'non-natural scalar')
    scalars(x);need(obj(x) and wire(x)==b,'noncanonical object line');return x
class Hash:
    def __init__(self):self.h=hashlib.sha256();self.n=0
    def add(self,b):self.h.update(b);self.n+=len(b)
    def part(self):return {'bytes':self.n,'sha256':self.h.hexdigest()}
def digest_bytes(b):
    h=Hash();h.add(b);return h.part()
def digest(path):
    h=Hash()
    with open(path,'rb') as f:
        for b in iter(lambda:f.read(CHUNK),b''):h.add(b)
    return h.part()
def start_bytes(path):
    with open(path,'rb') as f:b=f.read(MAX_START+1)
    need(len(b)<=MAX_START,'start exceeds capture cap; no sheet');return b
def key_for(raw):
    try:
        d=parse(raw);key=d.get('fixture_key') or d['batch']+'/'+d['start'];return key+'/'+d['reading'] if 'reading' in d else key
    except (ValueError,TypeError,KeyError,AttributeError):return 'start/unread'
def build_path(command,script):
    exe=shutil.which(command[0]);need(exe is not None,'no executable')
    exe=P(exe).resolve(strict=True);need(exe.is_file(),'not executable file')
    build=exe if script is None else P(script).resolve(strict=True)
    need(build.is_file(),'not script file')
    if script is not None:need(build!=exe,'script is interpreter')
    argv=[str(exe)]+([str(build)] if script is not None else [])+command[1:]
    # Neither --build nor shell expansion is accepted. Windows batch scripts are not direct executable mode.
    if os.name=='nt':need(exe.suffix.lower()=='.exe','Windows direct mode requires an exe; use explicit script mode')
    return argv,build,exe
def measure(build,exe):
    return {'file':digest(build),'interpreter':None if build==exe else digest(exe)}
def sync(f):f.flush();os.fsync(f.fileno())
def write_new(path,b):
    with open(path,'xb') as f:f.write(b);sync(f)
def capture(folder,raw,obs,command,script=None,timeout=60):
    argv,build,exe=build_path(command,script);before=measure(build,exe)
    fill={'{key}':key_for(raw),'{observer}':obs,'{bytes}':str(len(raw))}
    # First argv entries are resolved program/script paths, not placeholders.
    k=2 if script is not None else 1;argv=argv[:k]+[fill.get(a,a) for a in argv[k:]]
    write_new(folder/'start.json',raw);errors=[];stdin_ok=False;timed_out=False
    with open(folder/'record.jsonl','xb') as out,open(folder/'stderr.txt','xb') as err:
        p=subprocess.Popen(argv,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,shell=False,start_new_session=os.name!='nt')
        def kill():
            try:
                if os.name!='nt':os.killpg(p.pid,signal.SIGKILL)
                else:p.kill()
            except OSError:pass
        def deadline():
            nonlocal timed_out
            if p.poll() is None or any(t.is_alive() for t in threads):timed_out=True;kill()
        def feed():
            nonlocal stdin_ok
            try:p.stdin.write(raw);p.stdin.flush();stdin_ok=True
            except BrokenPipeError:pass
            except OSError as e:errors.append(e);kill()
            finally:
                try:p.stdin.close()
                except OSError:pass
        def pump(pipe,f,h):
            try:
                for b in iter(lambda:pipe.read(CHUNK),b''):
                    need(f.write(b)==len(b),'short capture write');h.add(b)
                sync(f)
            except (OSError,Bad) as e:errors.append(e);kill()
            finally:pipe.close()
        ho,he=Hash(),Hash();threads=[threading.Thread(target=feed,daemon=True),threading.Thread(target=pump,args=(p.stdout,out,ho),daemon=True),threading.Thread(target=pump,args=(p.stderr,err,he),daemon=True)]
        end_at=time.monotonic()+timeout;timer=threading.Timer(timeout,deadline);timer.start()
        try:
            for t in threads:t.start()
            rc=p.wait()
            for t in threads:t.join(max(0,end_at+1-time.monotonic()))
            need(not any(t.is_alive() for t in threads),'capture pipes did not drain within deadline; no sheet')
        finally:timer.cancel()
        need(not errors,'capture failed; no sheet')
    need(measure(build,exe)==before,'measured program file changed during run; no sheet')
    return {'build':before,'exit':rc,'timed_out':timed_out,'stdin_complete':stdin_ok,'start':digest_bytes(raw),'record':ho.part(),'stderr':he.part()}
class Lines:
    def __init__(self,raw,obs):
        self.obs=obs;self.n=0;self.contexts=0;self.events=0;self.ending=None;self.error=None;self.last_stop=None;self.last_event=None;self.unmatched=False;self.refused_selection=False;self.prefix=0;self.analyses=[]
        try:
            d=parse(raw);need(obj(d) and text(d['batch']) and text(d['start']),'start envelope')
            self.labels={'batch':d['batch'],'start':d['start'],'observer':obs}
            need(obj(d['context']) and obj(d['program']) and obj(d['grant']) and all(k in d['grant'] and natural(d['grant'][k]) for k in d['grant']),'start context')
            self.ctx={**d['context'],'entry':d['program']['entry'],'grant':d['grant'],'offered':d['offered'],'selection':d['selection']}
            self.schedule=d['context']['schedule']
        except (ValueError,KeyError,TypeError):self.labels=None
    def accept(self,b):
        self.n+=1
        if self.error:return
        try:
            x=canon(b);need(self.labels is not None,'start cannot supply labels')
            need(all(k in x and wire(x[k])==wire(v) for k,v in self.labels.items()),'wrong label')
            need(self.ending is None,'line after terminal')
            kind=x.get('kind')
            if kind in ('private-event','private-structure'):
                need('start_context' in x and obj(x['start_context']),'missing private start_context')
                ctx=x['start_context']
                need(all(k in ctx and wire(ctx[k])==wire(v) for k,v in self.ctx.items()),'missing or wrong start context member')
                self.contexts+=1
                need(all(text(x.get(k)) for k in ('definition','occurrence','site')) and x['site']==x['definition']+'.'+x['occurrence'],'private site identity')
                if kind=='private-event':
                    need(self.last_stop is None and not self.unmatched,'event after stop or unmatched')
                    need(text(x.get('event')) and text(x.get('phase')) and natural(x.get('visit')) and x['visit']>0 and (x.get('activation') is None or natural(x['activation'])),'private event identity')
                    need(obj(x.get('source')) and type(x.get('fragments')) is list and pair(x.get('committed_pair')) and natural(x.get('committed_prefix_before')) and natural(x.get('committed_prefix_after')),'private event witness members')
                    if self.events==0:need(self.n==1 and x['event']=='entry' and x['occurrence']=='entry' and x['activation'] is None,'first event is entry')
                    else:need(x['event']!='entry' and natural(x['activation']),'non-entry activation')
                    need(x['committed_prefix_before']==self.prefix,'committed prefix rewind or gap')
                    term=x.get('terminal');need(obj(term) and bool(term) and set(term)<={'commit','stop'},'applicable event terminal')
                    if 'commit' in term:
                        p=term['commit'];need(obj(p) and set(p)=={'definition','occurrence','site','visit','activation','commit_ordinal'} and all(wire(p[k])==wire(x[k]) for k in ('definition','occurrence','site','visit')) and wire(p['activation'])==wire(1 if x['activation'] is None else x['activation']) and natural(p['commit_ordinal']) and p['commit_ordinal']==x['committed_prefix_after'] and x['committed_prefix_after']==x['committed_prefix_before']+1 and x['phase']=='Commit','commit terminal shape')
                    else:need(x['committed_prefix_after']==x['committed_prefix_before'] and x['phase'] in ('HostStop','WorkCheck','PairCheck','ConstructionCheck'),'unpaid terminal shape')
                    if 'stop' in term:
                        z=term['stop'];need(obj(z) and (('axis' in z)!=('cause' in z)),'stop terminal shape')
                        loc={k:x[k] for k in ('definition','occurrence','site','visit')}
                        if 'axis' in z:
                            need('commit' not in term and z['axis'] in ('work','construction') and x['phase'] in ('WorkCheck','PairCheck','ConstructionCheck'),'axis refusal cannot commit')
                            need(wire(z)==wire(dict(**loc,axis=z['axis'],limiting_scope='serial-root',phase=x['phase'])),'refusal terminal members')
                        else:
                            need(text(z['cause']) and z.get('after') in ('before-quote','hold','commit') and ('commit' in term)==(z['after']=='commit'),'interruption edge and commit')
                            edge=z['after'];q=x.get('requested') if edge=='hold' else [0,0];need(pair(q),'stop outstanding pair')
                            expect=dict(**loc,after=edge,cause=z['cause'],phase='HostStop',committed_prefix=x['committed_prefix_after'],committed_pair=x['committed_pair'],outstanding_at_stop=q)
                            if edge!='before-quote':expect['scheduled_stage']='after_commit' if edge=='commit' else 'after_full_hold'
                            need(wire(z)==wire(expect),'interruption terminal members')
                    self.prefix=x['committed_prefix_after']
                    self.events+=1;self.last_event=x;self.last_stop=term.get('stop')
                else:
                    transition=x.get('transition');need(transition in ('analysis-enter','analysis-select','analysis-subject-cut','let-extension','rule-selection') and self.events>0 and natural(x.get('committed_prefix')) and pair(x.get('available')),'private structure witness')
                    need(not self.unmatched and x['committed_prefix']==self.prefix,'structure after unmatched or wrong prefix')
                    if transition in ('analysis-enter','analysis-select','analysis-subject-cut'):
                        key=(x['definition'],x['occurrence'],x.get('activation'),x.get('visit'))
                        need(natural(key[2]) and natural(key[3]) and key[3]>0,'analysis visit identity')
                        if transition=='analysis-enter':self.analyses.append(key)
                        else:need(bool(self.analyses) and self.analyses[-1]==key,'analysis scope/terminal imbalance');self.analyses.pop()
                    if self.last_stop is not None:
                        if transition=='rule-selection':
                            need(not self.refused_selection and self.last_event.get('event')=='call' and self.last_stop.get('axis')=='work' and x.get('selection')=='unreached','only refused-call selection may follow stop');self.refused_selection=True
                        else:
                            need(transition=='analysis-subject-cut' and 'stop' in x and wire(x['stop'])==wire(self.last_stop),'only matching analysis cut may follow stop');self.refused_selection=True
                    else:
                        need(transition!='analysis-subject-cut','subject cut without stop')
                        if transition=='rule-selection' and x.get('selection')=='unmatched':
                            need(self.last_event.get('event')=='call' and obj(x.get('failure')),'unmatched-call witness');self.unmatched=True
            elif kind=='pre-entry':
                need(self.n==1 and set(x)==set(self.labels)|{'kind','report'},'pre-entry envelope')
                r=x['report'];need(obj(r) and all(k in r for k in ('category','cause','detail','phase','locus','subject')) and text(r['category']) and text(r['cause']) and r['detail']==r['cause'] and r['phase']=='pre-entry' and obj(r['locus']) and obj(r['subject']),'pre-entry report')
                self.ending='pre-entry'
            elif kind=='public-projection':
                need(self.events>0 and set(x)==set(self.labels)|{'kind','projection','private_projection_accesses'} and type(x['private_projection_accesses']) is list,'projection envelope')
                v=x['projection'];need(obj(v),'projection object')
                ends=set(v)&{'result','stop','failure'};need(len(ends)==1,'one ending')
                which=next(iter(ends));need(which=='failure' or not self.analyses,'open analysis without selection or cut');expected={which,'public_actions','later_readable_state'}
                if self.obs=='linked-exact':
                    expected|={'selected_debit','available'};need(pair(v.get('selected_debit')) and pair(v.get('available')),'linked-exact pairs')
                need(set(v)==expected and v['public_actions']==[] and v['later_readable_state']=={},'projection members')
                if which=='result':need(self.last_stop is None and not self.unmatched and (natural(v['result']) or text(v['result'])),'result conflicts with earlier ending');self.ending='result'
                elif which=='failure':
                    need(self.last_stop is None and self.unmatched,'unmatched projection without witness or after stop')
                    f=v['failure'];need(obj(f) and set(f)=={'held','payload'} and f['held']==[] and obj(f['payload']) and set(f['payload'])=={'definition','arguments'} and text(f['payload']['definition']) and type(f['payload']['arguments']) is list and all(natural(a) or text(a) for a in f['payload']['arguments']),'failure form')
                    self.ending='unmatched'
                else:
                    stop=v['stop'];need(obj(stop) and obj(self.last_stop),'stop witness missing')
                    if set(stop)=={'axis'}:
                        need(stop['axis'] in ('work','construction') and self.last_stop.get('axis')==stop['axis'],'wrong cut');self.ending='cut'
                    else:
                        need(set(stop)=={'cause'} and text(stop['cause']) and self.last_stop.get('cause')==stop['cause'],'wrong stop')
                        s=self.schedule;e=self.last_event
                        need(obj(s) and s.get('cause')==stop['cause'] and s.get('selection')==[e.get('definition'),e.get('occurrence'),e.get('visit')] and s.get('after')==self.last_stop.get('after'),'not a scheduled stop')
                        self.ending='stop'
            else:raise Bad('unknown record line kind')
        except (ValueError,KeyError,TypeError,UnicodeError,RecursionError) as e:self.error=str(e) or 'invalid line'
def scan(path,raw,obs):
    h=Hash();lines=Lines(raw,obs)
    with open(path,'rb') as f:
        while True:
            b=f.readline(MAX_LINE+1)
            if not b:break
            h.add(b)
            if len(b)>MAX_LINE:
                lines.error='line exceeds inspection cap'
                for b in iter(lambda:f.read(CHUNK),b''):h.add(b)
                break
            lines.accept(b)
    return h.part(),lines
def scan_stderr(path):
    h=Hash();tail=b''
    with open(path,'rb') as f:
        for b in iter(lambda:f.read(CHUNK),b''):h.add(b);tail=(tail+b)[-8192:]
    # The reference reports Malformed as "program: ..."; do not mistake arbitrary stderr or storage for refusal.
    last=tail.rstrip(b'\r\n').rsplit(b'\n',1)[-1]
    refusal=bool(re.match(rb'(?i)^(?:document (?:refused|error)(?:\b|:)|refused document\b|program: .+ at /.*|program: the start has [0-9]+ pre-entry faults)',last))
    return h.part(),refusal
def ending(s,lines,refusal):
    if s['timed_out'] or not s['stdin_complete']:return 'incomplete'
    if s['exit']==2 and not s['record']['bytes'] and refusal:return 'document-refusal'
    if s['exit']!=0 or s['stderr']['bytes'] or lines.error or lines.ending is None:return 'incomplete'
    return lines.ending
def compare_files(folder,raw,obs,s):
    record,lines=scan(folder/'record.jsonl',raw,obs);stderr,refusal=scan_stderr(folder/'stderr.txt')
    need(record==s['record'] and stderr==s['stderr'] and digest_bytes(raw)==s['start'],'saved bytes do not match sheet')
    return lines,ending(s,lines,refusal)
def sheet(folder,raw,obs,s):
    # Verify staged files against the captured fingerprints; no reopened input used for the run or named digest.
    need(digest(folder/'start.json')==s['start'],'saved start changed during capture')
    lines,end=compare_files(folder,raw,obs,s)
    s.update(format='loom-run-2',observer=obs,ending=end)
    write_new(folder/'run.pending',wire(s))
    # No-clobber publication of complete sheet. Unsupported filesystem fails closed.
    os.link(folder/'run.pending',folder/'run.json');(folder/'run.pending').unlink()
    return s,lines
def run(folder,start,obs,command,script=None,timeout=60):
    need(obs in OBS,'observer');raw=start_bytes(start)
    folder.mkdir(mode=0o700) # exclusively reserve a new directory, never overwrite an old generation
    s=capture(folder,raw,obs,command,script,timeout)
    return sheet(folder,raw,obs,s)
def part(x):
    return obj(x) and set(x)=={'bytes','sha256'} and natural(x['bytes']) and text(x['sha256']) and bool(re.fullmatch('[0-9a-f]{64}',x['sha256']))
def load_sheet(folder):
    with open(folder/'run.json','rb') as f:b=f.read(16385)
    need(len(b)<=16384,'sheet size')
    # Unix signal is represented by a signed process returncode; canonical sheet uses a different grammar than record.
    s=parse(b);need(obj(s) and wire(s)==b and set(s)=={'build','exit','timed_out','stdin_complete','start','record','stderr','format','observer','ending'},'sheet members/bytes')
    need(s['format']=='loom-run-2' and s['observer'] in OBS and type(s['exit']) is int and type(s['timed_out']) is bool and type(s['stdin_complete']) is bool,'sheet types')
    need(all(part(s[k]) for k in ('start','record','stderr')) and obj(s['build']) and set(s['build'])=={'file','interpreter'} and part(s['build']['file']) and (s['build']['interpreter'] is None or part(s['build']['interpreter'])),'fingerprint fields')
    need(s['ending'] in ('result','cut','stop','pre-entry','unmatched','document-refusal','incomplete'),'ending kind');return s
def show(s,lines):
    print('Captured start, record and diagnostic match the sheet fingerprints.')
    print('Compared lines have the start labels.' if lines.n and not lines.error else 'Line agreement not established.')
    print('Grant compared on',lines.contexts,'private lines.' if lines.contexts else 'private lines; no grant was checked.')
    if lines.error:print('Record inspection:',lines.error)
    print('Recorded ending:',s['ending'],'exit:',s['exit'],'(terminal form only; not semantic correctness).')
    print('The sheet identifies measured file bytes, not proof of execution or correctness.')
def code(s):
    return 3 if s['ending']=='incomplete' else 2 if s['ending']=='document-refusal' else 0
def check(folder,command=None,script=None,timeout=60):
    s=load_sheet(folder);raw=start_bytes(folder/'start.json');lines,end=compare_files(folder,raw,s['observer'],s)
    need(end==s['ending'],'ending inconsistent with captured record and exit')
    show(s,lines)
    if command:
        with tempfile.TemporaryDirectory() as t:
            r=capture(P(t),raw,s['observer'],command,script,timeout)
            _,re_end=compare_files(P(t),raw,s['observer'],r)
            print('Replay measured the same file fingerprints.' if r['build']==s['build'] else 'Replay measured DIFFERENT build file fingerprints.')
            same=all(r[k]==s[k] for k in ('record','stderr','exit','timed_out','stdin_complete')) and re_end==end
            print('Replay output, diagnostic and exit match; completion and semantic correctness have not been proved.' if same else 'Replay output, diagnostic or exit differs.')
            if not same:return 1
    return code(s)
def main(a):
    cmd=None
    if '--' in a:i=a.index('--');cmd=a[i+1:];a=a[:i]
    script=None
    if len(a)>=2 and a[-2]=='--script':script=a[-1];a=a[:-2];need(bool(cmd),'script needs interpreter command')
    if len(a)==4 and a[0]=='run' and cmd:
        s,lines=run(P(a[1]),P(a[2]),a[3],cmd,script);show(s,lines);return code(s)
    if len(a)==2 and a[0]=='check' and cmd!=[]:return check(P(a[1]),cmd,script)
    raise Bad(__doc__)
if __name__=='__main__':
    try:sys.exit(main(sys.argv[1:]))
    except (OSError,ValueError,TypeError,KeyError,RecursionError) as e:print('No verified sheet:',e,file=sys.stderr);sys.exit(1)
