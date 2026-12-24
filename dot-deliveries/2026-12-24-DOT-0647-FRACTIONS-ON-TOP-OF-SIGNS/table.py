from pathlib import Path
import json
D=Path(__file__).parent
out=['# Observed best/worst prices by digit width', 'Whole unary-entry run incl caller. W and C extrema independently selected, finite samples only; may be different starts. 0/0 ratio not used. Binary and decimal panels distinct; prices are exact for each observation, not universal extrema.','']
for group,label in [('width','binary'),('decimal','decimal')]:
 file=D/f'RUN-{group}.log'
 if not file.exists():continue
 rows=[r for r in map(json.loads,file.read_text().splitlines())if r['match']]
 out += [f'## {label} digits','|Digits|Operation|n|W min/max (case IDs)|C min/max (case IDs)|','|---|---|---:|---|---|']
 for w in (1,10,100):
  for op in ('fromTwo','fracAdd','fracSub','fracMul','fracDiv','fracCmp','wholeRest'):
   p=[r for r in rows if r['width']==w and r['op']==op]
   if not p:continue
   def extrema(i):
    lo=min(p,key=lambda r:r['paid'][i]);hi=max(p,key=lambda r:r['paid'][i])
    return f"{lo['paid'][i]}/{hi['paid'][i]} ({lo['name']}, {hi['name']})"
   out.append(f'|{w}|{op}|{len(p)}|{extrema(0)}|{extrema(1)}|')
 out.append('')
(D/'PRICE-TABLE.md').write_text('\n'.join(out)+'\n')
