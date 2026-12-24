import pathlib,json
D=pathlib.Path(__file__).parent
rows=json.loads((D/'MODEL.json').read_text())+json.loads((D/'EXTRA-MODEL.json').read_text())
r2={r['id']:r for r in map(json.loads,(D/'SHIFT-R2.log').read_text().splitlines())}
def fmt(x):return '/'.join(map(str,x))
out=['# Exact count model and ordinary E3 observed prices','Source: MODEL.json, EXTRA-MODEL.json and native logs. W/C in each pair. R2 shift-1 separately frozen; original R1 retained. Mod uses fixed experimental grant, not formula.','', '|Case|Paid W/C|R1 grant|R1 ratio W/C|R2 shift grant|R2 ratio W/C|','|---|---:|---:|---:|---:|---:|']
for r in rows:
 a=fmt(r['paid']);g=fmt(r['grant']);rr='/'.join(f'{v:.2f}'for v in r.get('ratio',[])) or 'not formula'
 s=r2.get(r['id'])
 if s:sg=fmt(s['grant']);sr='/'.join(f'{v:.2f}'for v in s['ratios'])
 else:sg=sr='—'
 out.append(f"|{r['id']}|{a}|{g}|{rr}|{sg}|{sr}|")
out.extend(['','## Decomposition','Numbers from the exact tariff model before native replay; W/C; reads includes local/literal/entry/call, arithmetic add+sub, comparison separate, structural tuple/case/length/get. Each row sums exactly to paid.','', '|Case|Reads/entry/call|Compare|Add/sub|Tuple/case/length/get|','|---|---:|---:|---:|---:|'])
for r in rows:
 t=r['tariffs']
 def sumcat(k):return fmt([sum(t.get(a,[0,0])[i]for a in k)for i in (0,1)])
 out.append('|'+r['id']+'|'+'|'.join(sumcat(k)for k in (['local','literal','entry','call'],['compare'],['add','sub'],['tuple','case','length','get']))+'|')
(D/'TABLE.md').write_text('\n'.join(out)+'\n')
