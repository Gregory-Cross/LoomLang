"""Own tools for the review of 0366. Nothing here comes from the author's scripts.

run_raw    one purchase: exit code, stdout bytes, stderr bytes
rename_doc rename the names of a start document by ROLE (structure of PROGRAM-INPUT.md), never by text
expected   the record that a renamed start must give, from the record of the start with MARK names.
           A mark is a token that occurs nowhere else in the record, so a text substitution on the
           marked record is exact; the result is written again with keys sorted by UTF-8 bytes and
           compared with the real record byte for byte (key order included).
"""
import json,os,re,subprocess
EXE=os.environ.get('LOOM_EVAL','evaluator')  # set LOOM_EVAL to the built reference evaluator
OBS=('ordinary','linked-exact')
def dump(x): return json.dumps(x,ensure_ascii=False,separators=(',',':'))
def enc(d): return dump(d).encode()
def run_raw(raw,obs,key=None,exe=None,timeout=30):
    if key is None:
        try: j=json.loads(raw); key=j['batch']+'/'+j['start']
        except Exception: key='E3/unreadable'
    p=subprocess.run([exe or EXE,key,obs,'program-stdin',str(len(raw))],input=raw,capture_output=True,timeout=timeout)
    return p.returncode,p.stdout,p.stderr
def rows(out): return [json.loads(l) for l in out.split(b'\n') if l]
def canon(x):
    """UTF-8 byte order of keys at every depth, as program.ml obj does."""
    if isinstance(x,dict): return {k:canon(x[k]) for k in sorted(x,key=lambda k:k.encode())}
    if isinstance(x,list): return [canon(v) for v in x]
    return x
def write(rs): return b''.join(enc(canon(r))+b'\n' for r in rs)
MARK=re.compile(r'zQ[a-z]+[0-9]+Qz')
def subst(x,m):
    f=lambda s: MARK.sub(lambda g:m.get(g.group(),g.group()),s)
    if isinstance(x,str): return f(x)
    if isinstance(x,list): return [subst(v,m) for v in x]
    if isinstance(x,dict):
        r={}
        for k,v in x.items():
            k=f(k)
            if k in r: raise ValueError('two keys become one: '+k)
            r[k]=subst(v,m)
        return r
    return x
def expected(neutral_out,m): return write(subst(rows(neutral_out),m))
def kind(code,out,err):
    if code: return 'tool-error'
    last=json.loads(out.split(b'\n')[-2])
    if last['kind']=='pre-entry': return 'pre-entry'
    p=last['projection']; return 'return' if 'result' in p else 'failure' if 'failure' in p else 'stop'
def paid(out):
    ev=[r for r in rows(out) if r.get('kind')=='private-event']
    return ev[-1]['committed_pair'] if ev else [0,0]
