from panel import make,check_pred
from checker import compile_program,pack
import json,sys
from pathlib import Path
P=Path(__file__).resolve().parent
def main():
 sys.setrecursionlimit(50000);sys.set_int_max_str_digits(0);doc=compile_program()
 rows={r['key']:r for r in map(json.loads,(P/'SCALE-FRONTIER.jsonl').read_text().splitlines()) if r['status']=='MODEL_RETURN'}
 for sign in (1,-1):
  family='power-plus' if sign==1 else 'power-minus'
  for k in (8,16,32,64,128):
   d=(1<<(2*k))+sign;key=f'scale-{family}-{k}'
   if key not in rows:
    v=make(d,0);r=check_pred(dict(key=key,input=pack(v),expected='pell.0(⟨⟩)',cohort=family),doc,10000000)
    if r['status']=='MODEL_RETURN':rows[key]=r
 with (P/'SCALE-NATIVE.jsonl').open('w') as f:
  for r in rows.values():
   assert r['match'];f.write(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n')
 print('selected native scale',len(rows))
if __name__=='__main__':main()
