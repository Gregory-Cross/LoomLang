"""Frozen native panel. All attempted rows, including caps, are durable line by line."""
import json,sys,time
from pathlib import Path
from native import capture,TIME
from transport import make_doc
from oracle import accept
panel=json.loads(Path('PANEL.json').read_text())
m={(r['id'],r['arm']):r for r in map(json.loads,Path(sys.argv[1]).read_text().splitlines())}
exe,lock,log,rawdir=sys.argv[2:];rawdir=Path(rawdir)
budget=600.;spent=sum(json.loads(line)['actual']['wall_s'] for line in Path('NATIVE-SMOKE.log').read_text().splitlines() if line.startswith('{'))

def parse_linked(s):
    def go(i):
        assert s[i]=='⟨';i+=1
        if s[i]=='⟩':return [],i+1
        j=i
        while s[j].isdigit():j+=1
        assert j>i and s[j]==',';a=int(s[i:j]);tail,k=go(j+1);assert s[k]=='⟩';return [a]+tail,k+1
    w,j=go(0);assert j==len(s);return w

def step(out,which,g,root,provenance):
    global spent
    exp=m[g['id'],which]
    if spent+TIME>budget:
        row={'id':g['id'],'arm':which,'n':g.get('n'),'class':g.get('class'),'outcome':'NOT RUN-total-native-budget','provenance':provenance}
    else:
        d=make_doc(which,root,g['id'])
        # Raw exact captures for smoke are already retained. Main capture here is a fresh attempt.
        a=capture(exe,lock,d)
        spent+=a['wall_s']
        same=(a['outcome']=='return' and a['incomplete'] is None and a['result']==exp['rendered'] and a['sum_agrees'] and all(a[k]==exp[k] for k in ['W','C','events']))
        row={'id':g['id'],'arm':which,'n':g.get('n'),'class':g.get('class'),'provenance':provenance,'model_match':same,**a}
        if which=='checker' and g.get('class') is not None:
            row['wrong_refused']=a['outcome']=='return' and a['incomplete'] is None and a['result'] in ('truth.0(⟨⟩)','option.0(⟨⟩)')
    print(json.dumps(row,ensure_ascii=False,separators=(',',':')),file=out,flush=True)
    return row

with open(log,'w',encoding='utf8') as out:
 for index,g in enumerate(panel['good']):
    c=step(out,'constructor',g,g['parts'],'actual short-proof program')
    if c.get('model_match'):
        w=parse_linked(c['result']);assert w==g['word'] and accept([g['parts'],w]);source='actual returned linked word re-encoded flat'
    else:w=g['word'];source='independent oracle fallback; constructor not completed/matched'
    step(out,'checker',g,[g['parts'],w],source)
    if index<len(panel['bad']):
        bad=panel['bad'][index];step(out,'checker',bad,bad['root'],'independent wrong control')
    if index%20==0: print('processed partition',index+1,'of',len(panel['good']),'active child seconds',round(spent,3),flush=True)
print('done native active child seconds (including smoke)',round(spent,6),flush=True)
