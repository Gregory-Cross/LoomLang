from pathlib import Path
import json,collections
P=Path(__file__).parent
def show(e):
 k=e[0]
 if k=='var':return e[1]
 if k=='lit':return 'lit('+str(e[1])+')'
 if k=='caseLit':return f'lit({e[1]}.{e[2]}(empty))'
 if k=='let':return f'let {e[1]}={show(e[2])} in {show(e[3])}'
 if k=='call':return e[1]+'('+', '.join(map(show,e[2:]))+')'
 if k=='choose':return f'choose {show(e[1])} as {e[2]} {{'+ '; '.join(str(j)+': '+show(x) for j,x in e[3])+'; else: '+(show(e[4]) if e[4] else 'none')+'}'
 if k=='for':return f'for {e[1]} < {show(e[3])} from {e[2]}={show(e[4])} do {show(e[5])}'
 if k=='while':return f'while {e[1]}={show(e[2])} test {show(e[3])} matches {e[4]}.{e[5]} do {show(e[6])}'
 return k+'('+', '.join(map(show,e[1:]))+')'
def count(e):
 k=e[0]
 if k in ('var','lit','caseLit'):return 1
 if k=='let':return 1+count(e[2])+count(e[3])
 if k=='call':return 1+sum(map(count,e[2:]))
 if k=='choose':return 1+count(e[1])+sum(count(x) for _,x in e[3])+(count(e[4]) if e[4] else 0)
 if k=='for':return 1+count(e[3])+count(e[4])+count(e[5])
 if k=='while':return 1+count(e[2])+count(e[3])+count(e[6])
 return 1+sum(map(count,e[1:]))
(P/'listings').mkdir(exist_ok=True)
print('task\tmode\tbytes\tdefs\tnodes\tlines\tlisting_bytes\tW\tC\tE\tloop_turns\tself_replacements\tlogical_call_depth')
for r in map(json.loads,(P/'RESULTS.jsonl').read_text().splitlines()):
 t,m=r['task'],r['mode'];b=(P/'programs'/f'{t}-{m}.json').read_bytes();d=json.loads(b);defs=d['definitions']
 txt='input='+json.dumps(d['input'],separators=(',',':'))+'\n'+'\n'.join(k+'('+','.join(v['params'])+')='+show(v['body']) for k,v in defs.items())+'\n';(P/'listings'/f'{t}-{m}.txt').write_text(txt)
 repl=sum(x.get('kind')=='activation-replaced-model' for x in map(json.loads,(P/'traces'/f'{t}-{m}.jsonl').read_text().splitlines()))
 print(t,m,len(b),len(defs),sum(count(x['body']) for x in defs.values()),txt.count('\n'),len(txt.encode()),*r['paid'],r['events'],sum(r['turns'].values()),repl,r['peak_logical_call_depth'],sep='\t')
