from pathlib import Path
import json
P=Path(__file__).parent
def show(e):
 k=e[0]
 if k=='var':return e[1]
 if k=='lit':return 'lit('+str(e[1])+')'
 if k=='let':return f'let {e[1]} = {show(e[2])} in {show(e[3])}'
 if k=='call':return e[1]+'('+', '.join(map(show,e[2:]))+')'
 if k=='table':return f'table {e[1]} < {show(e[2])} of {show(e[3])}'
 if k=='choose':return f'choose {show(e[1])} as {e[2]} {{'+ '; '.join(str(j)+': '+show(x) for j,x in e[3])+'; else: '+(show(e[4]) if e[4] is not None else 'none')+'}'
 return k+'('+', '.join(map(show,e[1:]))+')'
def count(e):
 k=e[0]
 if k in ('lit','var'):return 1
 if k in ('let','table'):return 1+count(e[2])+count(e[3])
 if k=='call':return 1+sum(map(count,e[2:]))
 if k=='choose':return 1+count(e[1])+sum(count(x) for _,x in e[3])+(count(e[4]) if e[4] else 0)
 return 1+sum(map(count,e[1:]))
(P/'listings').mkdir(exist_ok=True)
print('task\tmode\tjson_bytes\tdefinitions\texpression_nodes\tlisting_lines\tlisting_bytes\tmax_private_row_slots\tpaidW\tpaidC\troot_length')
for r in map(json.loads,(P/'RESULTS.jsonl').read_text().splitlines()):
 t,m=r['task'],r['mode'];p=P/'programs'/f'{t}-{m}.json';b=p.read_bytes();d=json.loads(b);defs=d['definitions']
 txt='input = '+json.dumps(d['input'],separators=(',',':'))+'\n'+'\n'.join(k+'('+', '.join(v['params'])+') = '+show(v['body']) for k,v in defs.items())+'\n'
 (P/'listings'/f'{t}-{m}.txt').write_text(txt)
 print(t,m,len(b),len(defs),sum(count(x['body']) for x in defs.values()),txt.count('\n'),len(txt.encode()),r['max_private_row_slots'],*r['paid'],len(r['normalized'])-1,sep='\t')
