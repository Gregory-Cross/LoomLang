"""Replay unchanged public lines from 0281/0282; compare only prior predicted fields."""
import argparse,base64,fcntl,hashlib,json,resource,subprocess,tempfile,time
from pathlib import Path
from collections import Counter,defaultdict
D=Path(__file__).resolve().parent
I=D.parent/'inputs'
B=I/'dot-deliveries'
ELF_SHA='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
CAP=8*1024*1024
MEM=1024*1024*1024
def sha(b):return hashlib.sha256(b).hexdigest()
def limits():
    resource.setrlimit(resource.RLIMIT_AS,(MEM,MEM))
    resource.setrlimit(resource.RLIMIT_FSIZE,(CAP+1,CAP+1))
def getdir(n):
    ds=list(B.glob('*DOT-'+n+'-*'));assert len(ds)==1;return ds[0]
def load_lines(paths):
    out={}
    for p in paths:
        raw=p.read_bytes()
        assert raw.endswith(b'\n')
        for i,line in enumerate(raw.splitlines(keepends=True),1):
            assert line.endswith(b'\n') and not line.endswith(b'\r\n')
            v=json.loads(line);key=v['start'];assert key not in out
            out[key]=(v,line,p.name,i)
    return out
def verify_hashes():
    m=json.loads((D/'INPUT_BINDINGS.json').read_bytes());digest={p['path']:p for p in m['files']}
    assert len(digest)==154
    for path,r in digest.items():
        assert sha((I/path).read_bytes())==r['sha256'],path
    nested=0;unmounted=[]
    for path in digest:
        if not path.endswith('/OUTPUT_BINDINGS.json'):continue
        p=I/path
        for f in json.loads(p.read_bytes())['files']:
            rel=(p.parent/f['path']).relative_to(I).as_posix()
            if rel not in digest:
                assert 'DOT-0281-' not in rel and 'DOT-0282-' not in rel,rel
                unmounted.append(rel);continue
            assert digest[rel]['sha256']==f['sha256'],rel
            assert (I/rel).stat().st_size==f['bytes'],rel
            nested+=1
    print('nested manifest listed but unused/unmounted',len(unmounted))
    return nested
def bank_rows():
    p=getdir('0281');index=json.loads((p/'INDEX.json').read_bytes())
    for kind in ('documents','answers'):
        for e in index[kind]:
            blob=(p/e['path']).read_bytes()
            assert len(blob)==e['bytes'] and sha(blob)==e['sha256']
            assert len(blob.splitlines())==e['last']-e['first']+1
    docs=load_lines(sorted(p.glob('DOCUMENTS-*.jsonl')));ans=load_lines(sorted(p.glob('ANSWERS-*.jsonl')))
    assert docs.keys()==ans.keys() and len(docs)==1215
    p=getdir('0282');d2=load_lines([p/'STARTS.jsonl']);a2=load_lines(sorted(p.glob('ANSWERS-*.jsonl')))
    assert d2.keys()==a2.keys() and len(d2)==100
    for e in json.loads((p/'START-INDEX.json').read_bytes()):
        _,b,_,_=d2[e['id']]
        # Index may describe line payload or complete LF-terminated line. Verify exact intended convention.
        assert (len(b),sha(b))==(e['bytes'],e['sha256']) or (len(b)-1,sha(b[:-1]))==(e['bytes'],e['sha256'])
    for e in json.loads((p/'ANSWER-INDEX.json').read_bytes()):
        _,b,f,i=a2[e['id']]
        assert f==e['file'] and i==e['line']
        assert (len(b),sha(b))==(e['bytes'],e['sha256']) or (len(b)-1,sha(b[:-1]))==(e['bytes'],e['sha256'])
    rows=[]
    for bank,dd,aa in [('0281',docs,ans),('0282',d2,a2)]:
        for key,(doc,raw,pn,i) in dd.items():
            answer,ab,an,j=aa[key];assert doc['start']==answer['start']
            assert doc['selection']==['main','entry',1]
            rows.append({'bank':bank,'id':key,'doc':doc,'data':raw,'doc_file':pn,'doc_line':i,'answer':answer,'answer_sha':sha(ab),'answer_file':an,'answer_line':j})
    return rows
def render(v,nested=False):
    if type(v)==int:return str(v) if nested else v
    assert isinstance(v,list) and v
    if v[0]=='t':return '⟨'+','.join(render(x,True) for x in v[1:])+'⟩'
    if v[0]=='c':
        assert len(v)==4
        return str(v[1])+'.'+str(v[2])+'('+render(v[3],True)+')'
    raise AssertionError(v)
def expected(r,observer):
    a=r['answer']
    if r['bank']=='0281':
        end=a['end'];events=a['events']
        paid=[sum(e['request'][i] for e in events if e['outcome']=='paid') for i in (0,1)]
        n=sum(e['outcome']=='paid' for e in events)
        assert paid==a['paid'] and n==sum(a['rows'].values())
        if end=='return':projection={'result':render(a['result'])}
        elif end in ('work','construction'):projection={'stop':{'axis':end}}
        elif end=='B14':projection=None
        else:raise ValueError(end)
        if projection is not None:
            projection.update(public_actions=[],later_readable_state={})
            if observer=='linked-exact':
                e=next((e for e in events if e['site']=='main.entry' and e['quote_ordinal']==1 and e['outcome']=='paid'),None)
                projection.update(selected_debit=e['request'] if e else [0,0],available=e['after'] if e else a['available'])
        return {'outcome':end,'projection':projection,'paid':paid,'commits':n}
    projection=a['ordinary' if observer=='ordinary' else 'linked_exact']
    end='return' if 'result' in projection else 'failure' if 'failure' in projection else projection['stop']['axis']
    es=[v for v in a['trace'] if v[0]=='E'];pd=[sum(e[8][i] for e in es) for i in (0,1)]
    count=sum(any(e[8]) for e in es)
    assert pd==a['paid'] and count==a['events_paid']==sum(a['counts'].values())
    return {'outcome':end,'projection':projection,'paid':pd,'commits':count}
def inspect_capture(out,err,code,fault):
    def read(f):f.seek(0);b=f.read(CAP+1);return b
    b=read(out);s=read(err)
    if len(b)>CAP or len(s)>CAP:fault='stream-cap'
    if code is not None and code<0 and fault is None:fault='signal-'+str(-code)
    paid=[0,0];n=0;cum=[0,0];proj=[];pre=[];kinds=Counter();parse=None
    if b:
        try:
            assert b.endswith(b'\n')
            for ln in b.splitlines():
                v=json.loads(ln);k=v['kind'];kinds[k]+=1
                if k=='private-event':
                    for i,d in enumerate(v['event_debit']):paid[i]+=d
                    n+=v['committed_prefix_after']-v['committed_prefix_before'];cum=v['committed_pair']
                elif k=='public-projection':proj.append(v['projection'])
                elif k=='pre-entry':pre.append(v['report'])
        except (ValueError,KeyError,TypeError,AssertionError) as e:parse=type(e).__name__
    p=proj[0] if len(proj)==1 else None
    if fault or parse:outcome='incomplete'
    elif code==2 and not b:outcome='B14-candidate'
    elif code!=0:outcome='unexpected-exit'
    elif pre:outcome='pre-entry'
    elif p is None:outcome='projection-cardinality'
    elif 'result' in p:outcome='return'
    elif 'failure' in p:outcome='failure'
    elif 'stop' in p:outcome=p['stop'].get('axis','host')
    else:outcome='unknown'
    result=dict(outcome=outcome,exit=code,incomplete=fault,parse_error=parse,projection=p,projection_count=len(proj),pre_entry_count=len(pre),
                paid=paid,commits=n,cumulative=cum,record_bytes=len(b),record_sha256=sha(b),diagnostic_bytes=len(s),diagnostic_sha256=sha(s),record_kinds=dict(kinds))
    return result,b,s
def compare(exp,got):
    errors={}
    def ck(k,a,b):
        if a!=b:errors[k]=[a,b]
    end=exp['outcome']
    ck('incomplete',got['incomplete'],None)
    ck('parse_error',got['parse_error'],None)
    if end=='B14':
        ck('exit',got['exit'],2);ck('stdout_bytes',got['record_bytes'],0);ck('projection_count',got['projection_count'],0);ck('pre_entry_count',got['pre_entry_count'],0)
        ck('candidate',got['outcome'],'B14-candidate')
        # source predicts exit2 and no canonical bytes, no exact diagnostic bytes promised.
    else:
        ck('exit',got['exit'],0);ck('outcome',got['outcome'],end);ck('projection_count',got['projection_count'],1);ck('pre_entry_count',got['pre_entry_count'],0);ck('diagnostic_bytes',got['diagnostic_bytes'],0)
        # normalize only axis spelling: E3 observation API can use W/C, older paper labels full words.
        pp=got['projection']
        if isinstance(pp,dict) and 'stop' in pp and pp['stop'].get('axis') in ('W','C'):
            pp={**pp,'stop':{**pp['stop'],'axis':{'W':'work','C':'construction'}[pp['stop']['axis']]}}
        ck('projection',pp,exp['projection'])
    ck('paid',got['paid'],exp['paid']);ck('commits',got['commits'],exp['commits']);ck('cumulative',got['cumulative'],exp['paid'])
    return errors
def capture(exe,row,observer):
    exp=expected(row,observer);doc=row['doc'];b=row['data']
    begin=time.monotonic();exit_code=None;fault=None
    with tempfile.TemporaryFile(dir=D) as out,tempfile.TemporaryFile(dir=D) as err:
        try:
            cp=subprocess.run([str(exe),doc['batch']+'/'+doc['start'],observer,'program-stdin',str(len(b))],input=b,stdout=out,stderr=err,timeout=20,preexec_fn=limits,check=False)
            exit_code=cp.returncode
        except subprocess.TimeoutExpired:fault='timeout'
        except OSError as e:fault='launch-'+str(e.errno)
        got,raw,diag=inspect_capture(out,err,exit_code,fault)
    # axis normalization in outcome where applicable, no other concessions.
    got['outcome']={'W':'work','C':'construction'}.get(got['outcome'],got['outcome'])
    errors=compare(exp,got)
    rec={'bank':row['bank'],'id':row['id'],'observer':observer,'doc_file':row['doc_file'],'doc_line':row['doc_line'],'doc_bytes':len(b),'doc_sha256':sha(b),'answer_file':row['answer_file'],'answer_line':row['answer_line'],'answer_sha256':row['answer_sha'],'expected':exp,'actual':got,'differences':errors,'elapsed_s':round(time.monotonic()-begin,4)}
    if diag:
        with (D/'DIAGNOSTICS.jsonl').open('a') as f:
            f.write(json.dumps({'bank':row['bank'],'id':row['id'],'observer':observer,'bytes':len(diag),'sha256':sha(diag),'base64':base64.b64encode(diag).decode(),'text':diag.decode('utf-8','replace')},separators=(',',':'))+'\n')
    if row['id'] in ('P001-F','P344-X','F001','S037') or errors:
        # preserve exact raw samples only below one artifact bound; otherwise keep digest and bounded prefix.
        suffix='complete' if len(raw)<220_000 else 'prefix'
        if not errors or len(raw)<220_000:
            (D/f'CAPTURE-{row["bank"]}-{row["id"]}-{observer}-{suffix}.txt').write_bytes(raw[:219_999])
    return rec
def freeze_precheck():
    nested=verify_hashes();rows=bank_rows()
    print('nested payload bindings checked',nested,'rows',len(rows))
    ct=Counter();sums=defaultdict(lambda:[0,0,0])
    for r in rows:
        for obs in ('ordinary','linked-exact'):
            e=expected(r,obs);ct[obs,e['outcome']]+=1
            q=sums[r['bank'],obs]
            q[0]+=e['paid'][0];q[1]+=e['paid'][1];q[2]+=e['commits']
    for obs in ('ordinary','linked-exact'):
        assert {k[1]:v for k,v in ct.items() if k[0]==obs}=={'return':513,'work':458,'construction':299,'failure':35,'B14':10}
    print('expected outcomes',ct);print('expected aggregates',dict(sums))
    return rows
def main():
    ap=argparse.ArgumentParser();ap.add_argument('exe',type=Path,nargs='?');ap.add_argument('lock',nargs='?');ap.add_argument('--precheck',action='store_true');a=ap.parse_args()
    rows=freeze_precheck()
    if a.precheck:return
    exe=a.exe.resolve();assert sha(exe.read_bytes())==ELF_SHA
    plan=[(r,o) for r in rows for o in ('ordinary','linked-exact')];assert len(plan)==2630
    finished={}
    for p in sorted(D.glob('RUNS-*.jsonl')):
        for ln in p.read_text().splitlines():
            r=json.loads(ln);k=(r['bank'],r['id'],r['observer']);assert k not in finished;finished[k]=r
    plan=[(r,o) for r,o in plan if (r['bank'],r['id'],o) not in finished]
    print('ELF SHA',ELF_SHA,'prior completed',len(finished),'remaining',len(plan),flush=True)
    # limit 125 records per file; observed max expected record entry <2KiB
    idx=len(list(D.glob('RUNS-*.jsonl')));total=0;diff=0;batch=0
    while plan:
        want=time.monotonic()
        with open(a.lock,'a+b') as lk:
            fcntl.flock(lk,fcntl.LOCK_EX);wait=time.monotonic()-want;start=time.monotonic();n=0;batch+=1
            while plan and n<200 and (n==0 or time.monotonic()-start<5):
                row,obs=plan.pop(0);rec=capture(exe,row,obs);total+=1;n+=1;diff+=bool(rec['differences'])
                if (total-1)%125==0:idx+=1
                p=D/f'RUNS-{idx:02}.jsonl'
                with p.open('a') as f:f.write(json.dumps(rec,ensure_ascii=False,separators=(',',':'))+'\n')
                if rec['differences']:print('DIFF',rec['bank'],rec['id'],obs,rec['differences'],flush=True)
        print('batch',batch,'wait',round(wait,3),'active',round(time.monotonic()-start,3),'count',n,'done',total,'diff',diff,flush=True)
    print('FINISHED',total,'previous',len(finished),'differences',diff,flush=True)
if __name__=='__main__':main()
