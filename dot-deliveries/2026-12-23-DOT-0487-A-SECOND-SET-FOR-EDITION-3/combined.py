import pathlib,json,sys,hashlib,importlib.util
q=pathlib.Path(sys.argv[1]).resolve();d=q/'delivery';p=d/'combined';p.mkdir(exist_ok=True)
sp=importlib.util.spec_from_file_location('cand',d/'base-candidates.py');m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
pool={'v':2,'one':1};sites={};roots=[];values=[];w=1;c=0;h=0
for n in range(8,28):
 a=1<<(n-1);pool[f't{n}']=['tuple',['v']*n];pool[f'a{n}']=a
 sites[f'lin{n}']=['literal',f't{n}'];sites[f'l{n}']=['length',f'lin{n}'];roots.append(f'l{n}');values.append(str(n));w+=2+n.bit_length();c+=n.bit_length();h+=n.bit_length()
 for j in range(n):sites[f't{n}v{j}']=['literal','v']
 sites[f'tup{n}']=['tuple',[f't{n}v{j}' for j in range(n)]];roots.append(f'tup{n}');values.append('⟨'+','.join(['2']*n)+'⟩');w+=4*n+1;c+=n+1;h+=1
 for op in ['add','sub']:
  sites[f'{op}{n}a']=['literal',f'a{n}'];sites[f'{op}{n}b']=['literal','one'];sites[f'{op}{n}']=['prim',op,[f'{op}{n}a',f'{op}{n}b']]
  val,ww,cc=m.quote(op,a,1);w+=ww+2;c+=cc;h+=val.bit_length() or 1;roots.append(f'{op}{n}');values.append(str(val))
sites['r']=['tuple',roots];w+=h+len(roots)+1;c+=len(roots)+1
doc=m.start('all-edges',{'a':0,**pool},sites,'r');doc['grant']={'W':100000,'C':100000}
raw=(json.dumps(doc,ensure_ascii=False,separators=(',',':'))+'\n').encode();(p/'all-edges.json').write_bytes(raw)
(p/'prediction.json').write_text(json.dumps(dict(name='all-edges',document=hashlib.sha256(raw).hexdigest(),result='⟨'+','.join(values)+'⟩',paid=[w,c]),ensure_ascii=False,indent=2)+'\n')
