import pathlib,sys,json,hashlib,copy
q=pathlib.Path('q0571');sys.path[:0]=[str(q/'delivery'),str(q/'inputs/compiler/m2/machine')]
import draw,rule_reader,rule_machine,a1_emit
out=q/'blind';out.mkdir(exist_ok=True)
rows=[]
for i in range(100):
 d=draw.draw(i);raw=(json.dumps(d,separators=(',',':'))+'\n').encode()
 try:b=a1_emit.emit(raw,'production')[0];m=rule_reader.read(b,d);ma=rule_machine.Machine(m,d);e,end,s,n=ma.run();p=ma.printer.render('ordinary',end,s)
 except Exception:continue
 if len(p.splitlines())<10:continue
 k=len(rows)+1;(out/f'{k}.c').write_bytes(b);meta={x:copy.deepcopy(v) for x,v in d.items() if x!='program'};(out/f'{k}.offer.json').write_text(json.dumps(meta,indent=2)+'\n');(q/'work'/f'blind-{k}.json').write_bytes(raw);rows.append([k,i,hashlib.sha256(b).hexdigest(),hashlib.sha256(b'\n'.join(p.splitlines()[:10])+b'\n').hexdigest()])
 if len(rows)==5:break
(q/'work'/'blind-expected.json').write_text(json.dumps(rows,indent=2));print(len(rows),rows)
