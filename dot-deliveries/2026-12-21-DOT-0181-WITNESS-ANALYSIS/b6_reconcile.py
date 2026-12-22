"""Independent B6 sheet-worked table; no evaluator import or execution.

CASES-ANALYSIS-CHOICE 13–27, 35–63, 77–96, 102–159, 163–199.
For each row the named paid path is a hand-derived list with entry.
A formation's width-two local operand costs (4,2); every other entry is (1,0).
The input and transition sheet is not an expected-output archive.
"""
import argparse
from collections import Counter
import json
from pathlib import Path
import re

# Lists are in event order. The final fields are the derived ordinary result
# or a non-paying quote/refusal. E.g. G38 omits any chosen branch.
E='entry'
N=['option',0,['tuple']]
routes={
 1:([E,'n3','n5','n0'],2), 2:([E,'n3','n0'],N),
 3:([E,'n3','n5','n0'],2), 4:([E,'n3','n0'],N),
 6:([E,'n3','n0'],N), 7:([E,'n3','n4','n0'],5),
 8:([E,'n3','n0'],N), 9:([E,'n3','n0'],N),
 21:([E,'n3','n4','n0'],2), 22:([E,'n3','n5','n0'],5),
 23:([E,'n3','n4','n0'],5), 24:([E,'n3','n5','n0'],['ch0',0,['tuple']]),
 25:([E,'n3','n4','n0'],['tuple']),
 26:([E,'n3','n6','n7','n0'],5), 27:([E,'n3','n6','n7','n0'],['ch1',0,5]),
 28:([E,'n3','n6','n0'],N),
 33:([E,'n3','n0'],N), 34:([E,'n3','n5','n0'],2),
 35:([E,'n6',('n3',4,2),'n4','n0'],2),
 38:([E,'n6',('n3',4,2),'n0'],N),
}
refusals={
 29:([E,'n3','n5'],'n0','work'),
 30:([E,'n3'],'n5','work'),
 31:([E],'n3','work'),
 32:([],E,'work'),
 36:([E,'n6'],'n3','construction'),
 37:([E,'n6',('n3',4,2),'n4'],'n0','work'),
}
pre={
 5:'root-choice-descriptor',10:'unknown-choice',11:'arm-range',
 12:'duplicate-arm',13:'incomplete-coverage',14:'duplicate-declaration',
 15:'builtin-redeclared',16:'root-case-range',17:'root-case-range',
 18:'root-case-range',19:'unadmitted-handle',20:'missing-grant',
}

def derive(md):
    rec=[]
    for n, line in enumerate(md.splitlines(),1):
        m=re.match(r'^\| G(\d+) \| (P\d+) \| (h\d+) \| (A\d+) \| \x60(\{.*\})\x60 \|$',line)
        if not m:continue
        k=int(m[1]);g=json.loads(m[5]);row={'id':f'G{k:02}','program':m[2],
            'offered':m[3],'map':m[4],'grant':g,'sheet_line':n}
        if k in pre:
            row|={'kind':'pre-entry','ground':pre[k],'committed_sites':[]}
        else:
            seq=routes[k][0] if k in routes else refusals[k][0]
            path=[]
            w,c=g['W'],g['C']
            sel=[0,0]; avail=None
            for t in seq:
                site,wc,cc=(t,1,0) if isinstance(t,str) else t
                w-=wc;c-=cc; path.append(site)
                if site=='n0':
                    assert avail is None
                    sel=[wc,cc];avail=[w,c]
            assert w>=0 and c>=0
            if k in routes:
                row|={'kind':'return','ordinary':{'return':routes[k][1]}}
            else:
                x,axis=refusals[k][1:]
                bill=(4,2) if k==36 else (1,0)
                assert w<bill[0] if axis=='work' else w>=bill[0] and c<bill[1]
                row|={'kind':'allowance-stop','ordinary':{'stop':axis},'refusal_site':x}
            row|={'committed_sites':path,'final_pair':[w,c],
                  'linked-exact':row['ordinary']|{'selected_debit':sel,'available':avail or [w,c]}}
        rec.append(row)
    assert len(rec)==38 and {int(x['id'][1:]) for x in rec}==set(range(1,39))
    return rec

def audit(rows,preds,old):
    diffs=[];entry_label=[];n=0
    for e,p,q in zip(rows,preds,old,strict=True):
        assert e['id']==p['start']==q['start'] and e['program']==p['program']
        id=e['id']
        for obs in ['ordinary','linked-exact']:
            n+=1;r=p[obs];first=q[obs]
            if r['status']!=e['kind']:
                diffs.append([id,obs,'status',r['status'],e['kind']]);continue
            if e['kind']=='pre-entry':
                if [x['code'] for x in r['grounds']]!=[e['ground']]:
                    diffs.append([id,obs,'ground',r['grounds'],e['ground']])
                continue
            if r['projection']!=e[obs]:
                diffs.append([id,obs,'projection',r['projection'],e[obs]])
            actual=[x['key'][1] for x in r['events'] if x['terminal']=='commit']
            if actual!=e['committed_sites']:
                diffs.append([id,obs,'committed-sites',actual,e['committed_sites']])
            if r['settled']!=e['final_pair']:
                diffs.append([id,obs,'final-pair',r['settled'],e['final_pair']])
            if e['kind']=='allowance-stop' and r['outcome']['key'][1]!=e['refusal_site']:
                diffs.append([id,obs,'site',r['outcome']['key'],e['refusal_site']])
            for a,b in zip(r['events'],first['events'],strict=True):
                if a['kind']=='entry' and b['key'][1]!=a['key'][1]:
                    entry_label.append([id,obs,b['key'],a['key']])
            assert r['projection']==first['projection']  # freeze was not tuned to a public answer
    return {'starts':len(rows),'modeled_observers':n,
            'sheet_counts':dict(Counter(x['kind'] for x in rows)),
            'reconciled_differences':diffs,'first_model_entry_label_differences':entry_label,
            'independent_recorded_answers':'NOT RUN: named sheet supplies starts/rules, not expected capture bytes'}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('sheet',type=Path);ap.add_argument('model',type=Path)
    a=ap.parse_args()
    rows=derive(a.sheet.read_text(encoding='utf-8'))
    result=audit(rows,json.loads(a.model.read_text()),json.loads(Path('B6-PREDICTIONS-V1.json').read_text()))
    Path('B6-HAND-DERIVATION.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    Path('B6-RECONCILIATION.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print('B6 sheet audit:',{k:(len(v) if isinstance(v,list) else v) for k,v in result.items()})
    assert not result['reconciled_differences']
if __name__=='__main__':main()
