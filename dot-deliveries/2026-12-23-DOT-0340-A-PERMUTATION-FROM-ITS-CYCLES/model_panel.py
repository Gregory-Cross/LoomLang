"""Complete frozen panel under a separate exact E3 tariff model. Also compares bound 0329 outputs."""
import ast,json,sys,time
from pathlib import Path
from model import measure,render,unlist,YES
from transport import make_doc,digest,bytes_doc
from oracle import accept,cycles,stats
panel=json.loads(Path('PANEL.json').read_text());lean={}
for line in Path(sys.argv[1]).read_text().splitlines():
 p,w=map(ast.literal_eval,line.split('\t'));lean[tuple(p)]=w
with Path(sys.argv[2]).open('w') as out,Path(sys.argv[3]).open('w') as comp:
 for g in panel['good']:
    ps=g['parts'];d=make_doc('constructor',ps,g['id']);v,m=measure(d);w=unlist(v)
    assert w==g['word'] and accept([ps,w]),g
    print(json.dumps({'id':g['id'],'arm':'constructor','n':g['n'],'parts':ps,'rendered':render(v),'input_sha256':digest(bytes_doc(d)),**m},ensure_ascii=False),file=out)
    d=make_doc('checker',[ps,w],g['id']);v,m=measure(d);assert v==YES,g
    print(json.dumps({'id':g['id'],'arm':'checker','n':g['n'],'parts':ps,'rendered':render(v),'input_sha256':digest(bytes_doc(d)),**m},ensure_ascii=False),file=out)
    if g['n']<=12:
      lw=lean[tuple(ps)];assert accept([ps,lw]);print(json.dumps({'parts':ps,'short':w,'lean':lw,'same':w==lw}),file=comp)
 for g in panel['bad']:
    d=make_doc('checker',g['root'],g['id']);v,m=measure(d);assert v!=YES and not accept(g['root']),g
    print(json.dumps({'id':g['id'],'arm':'checker','class':g['class'],'rendered':render(v),'input_sha256':digest(bytes_doc(d)),**m},ensure_ascii=False),file=out)
print('model panel complete:',len(panel['good']),'both arms,',len(panel['bad']),'wrong controls')
