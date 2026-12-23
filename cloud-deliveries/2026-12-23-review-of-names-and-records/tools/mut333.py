import sys,os,shutil,subprocess,json,base64,gzip,glob,hashlib,concurrent.futures as cf
S,F=sys.argv[1:]
A=glob.glob(S+'/w/0333/dot-deliveries/*')[0]
docs=[json.loads(l) for p in sorted(glob.glob(A+'/archive/starts-bank-*')) for l in gzip.decompress(base64.b64decode(open(p).read())).decode().splitlines()]
print(len(docs),list(docs[0])[:6])
def raw(d):
    if 'raw_b64' in d: return base64.b64decode(d['raw_b64'])
    if 'context' in d: return json.dumps(d,ensure_ascii=False,separators=(',',':')).encode()
    for k in ('doc','document','bytes','start_json','raw'):
        if k in d: return d[k].encode() if isinstance(d[k],str) else json.dumps(d[k],ensure_ascii=False,separators=(',',':')).encode()
bank=[raw(d) for d in docs]; gaps=[l.encode() for l in open(F+'/0333/gap-starts.jsonl').read().splitlines()]
exp={}
for f in ('expected-145','gap-expected'):
    for l in open(f'{F}/0333/{f}.jsonl'):
        r=json.loads(l)
        for o in ('ordinary','linked-exact'): exp[r['start'],o]=r[o] if isinstance(r[o],str) else r[o]['sha256']
def run(ev,docs):
    def one(x):
        b,o=x; d=json.loads(b); k=d['batch']+'/'+d['start']
        out=subprocess.run([ev,k,o,'program-stdin',str(len(b))],input=b,capture_output=True).stdout
        return exp.get((d['start'],o),exp.get((d['start'].split('-')[0],o)))!=hashlib.sha256(out).hexdigest()
    with cf.ThreadPoolExecutor(2) as p: return sum(p.map(one,[(b,o) for b in docs for o in ('ordinary','linked-exact')]))
M={'none':None,'payload tuple of any size counts as empty':('                     | Tuple_node 0 -> None','                     | Tuple_node _ -> None'),
'a case as payload counts as empty':('                     | Tuple_node 0 -> None','                     | Tuple_node 0 | Case_node _ -> None')}
env=dict(os.environ,PATH=S+'/conda/envs/oc/bin:'+os.environ['PATH'])
for n,m in M.items():
    ev=S+'/new55/evaluator'
    if m:
        d=S+'/mut'; shutil.rmtree(d,ignore_errors=True); shutil.copytree(S+'/new55',d); p=d+'/program.ml'; s=open(p).read(); assert s.count(m[0])==1; open(p,'w').write(s.replace(*m))
        subprocess.run('ocamlopt -c program.ml admission.mli admission.ml driver.ml && ocamlopt -o evaluator nat.cmx json.cmx json_in.cmx probe_switch.cmx core.cmx resolved_graph.cmx arithmetic.cmx program.cmx admission.cmx driver.cmx',shell=True,cwd=d,env=env,check=True); ev=d+'/evaluator'
    print(n,'| 145 starts:',run(ev,bank),'of 290 streams differ | 28 gap starts:',run(ev,gaps),'of 56')
