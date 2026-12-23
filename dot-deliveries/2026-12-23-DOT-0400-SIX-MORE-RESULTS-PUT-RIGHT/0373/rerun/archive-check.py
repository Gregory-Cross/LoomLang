import pathlib,sys,json,resource,base64,lzma,hashlib,collections,contextlib,os,runpy
resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
P=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(P))
with open(os.devnull,'w')as f,contextlib.redirect_stdout(f):ns=runpy.run_path(str(P/'rerun/border.py'))
idx={r['name']:r for r in json.loads((P/'ARCHIVES.json').read_text())}
def unpack(k):
 z=idx[k];b=lzma.decompress(base64.b64decode(b''.join((P/f).read_bytes()for f in z['parts']),validate=True));assert len(b)==z['bytes'] and hashlib.sha256(b).hexdigest()==z['sha256'];return b
for k,z in idx.items():
 b=unpack(k);print('archive-verified',k,len(b),z['sha256'])
for k in ('library','checkers'):
 rows=[json.loads(x)for x in unpack(k).splitlines()]
 print(k,len(rows),sum(x['same_answer']for x in rows),sum(x['old']['cost'][0]for x in rows),sum(x['new']['cost'][0]for x in rows),sum(x['new']['cost'][0]>x['old']['cost'][0]for x in rows))
 for op in sorted({r['kind']for r in rows}):
  a=[r for r in rows if r['kind']==op];print('op',op,len(a),sum(x['same_answer']for x in a),sum(x['new']['cost'][0]>x['old']['cost'][0]for x in a))
rows=[json.loads(x)for x in unpack('break-even').splitlines()]
for op in ('nmul','ladder','frac_rem'):
 a=[r for r in rows if r['helper']==op and r.get('same')];lost=[r for r in a if r['new'][0]>r['old'][0]]
 print(op,len(a),'old_cheaper',len(lost),'new_cheaper',sum(r['new'][0]<r['old'][0]for r in a),'ties',sum(r['new'][0]==r['old'][0]for r in a))
 if op=='nmul':
  # known exact Pell recurrence, not original library identity proof
  m=[r for r in a if (r['old'][0],r['new'][0])==(ns['oldW'](r['a'],r['b']),ns['newW'](r['a'],r['b']))]
  print('nmul matching Pell formulas',len(m),'of',len(a),'first discrepancy',next((r for r in a if r not in m),None))
print('incompletes',sum('not_run'in r for r in rows))
