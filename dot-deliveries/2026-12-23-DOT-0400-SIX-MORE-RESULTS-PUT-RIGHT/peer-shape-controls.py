import pathlib,sys,json,importlib.util
P=pathlib.Path(__file__).resolve().parent
def mod(name,path):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
rows=[]
for num in ('0374','0379'):
 for old in ('original-notation.py','peer-notation.py'):
  m=mod(num+old,P/num/old)
  modes=[('explicit',m.inverse,lambda t:m.parse(t,graph_only=True)[0])]if num=='0374'else[('compact',m.emit_compact,m.parse_compact),('nested',m.emit_nested,m.parse_nested)]
  for row in json.load(open(P/'MALFORMED-CONTROLS.json'))['cases']:
   if 'graph'not in row:continue
   g=row['graph']
   for mode,emit,parse in modes:
    try:h=parse(emit(g));status='same'if json.dumps(g,sort_keys=True)==json.dumps(h,sort_keys=True)else'changed'
    except Exception as e:status='refused:'+type(e).__name__+':'+str(e)[:160]
    rows.append({'version':old,'form':mode,'case':row['case'],'status':status})
(P/'PEER-SHAPE-CONTROLS.json').write_text(json.dumps(rows,ensure_ascii=True,indent=1)+'\n')
for r in rows:
 if r['status']=='changed' and r['version']=='peer-notation.py':print(r)
