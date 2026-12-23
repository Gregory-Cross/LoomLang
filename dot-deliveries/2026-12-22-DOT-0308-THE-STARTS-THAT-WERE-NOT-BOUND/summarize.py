"""Reconcile every actual capture row with frozen original line and expectation."""
from pathlib import Path
from collections import Counter,defaultdict
from replay import bank_rows,expected,compare,sha,D
import base64,json
def main():
    rows=bank_rows()
    expect={(r['bank'],r['id'],obs):r for r in rows for obs in ('ordinary','linked-exact')}
    found={}
    for p in sorted(D.glob('RUNS-*.jsonl')):
        for line in p.read_text().splitlines():
            rec=json.loads(line);k=(rec['bank'],rec['id'],rec['observer']);assert k in expect and k not in found
            r=expect[k];got=rec['actual'];exp=expected(r,k[2])
            assert rec['doc_sha256']==sha(r['data']) and rec['doc_bytes']==len(r['data']) and rec['answer_sha256']==r['answer_sha']
            assert rec['expected']==exp and rec['differences']==compare(exp,got)
            found[k]=rec
    pending=sorted(set(expect)-set(found));tot=defaultdict(Counter);debits=defaultdict(lambda:[0,0,0]);diagnostics=[]
    for rec in found.values():
        k=(rec['bank'],rec['observer']);a=rec['actual'];e=rec['expected'];c=tot[k];c['attempted']+=1;c['expected_'+e['outcome']]+=1;c['actual_'+a['outcome']]+=1
        c['pass']+=int(not rec['differences'])
        d=debits[k];d[0]+=a['paid'][0];d[1]+=a['paid'][1];d[2]+=a['commits']
        if a['diagnostic_bytes']:diagnostics.append(rec)
    dd={}
    p=D/'DIAGNOSTICS.jsonl'
    if p.exists():
        for ln in p.read_text().splitlines():
            r=json.loads(ln);k=(r['bank'],r['id'],r['observer']);assert k in found and k not in dd
            b=base64.b64decode(r['base64'],validate=True);a=found[k]['actual']
            assert len(b)==r['bytes']==a['diagnostic_bytes'] and sha(b)==r['sha256']==a['diagnostic_sha256']
            assert b.decode('utf-8','replace')==r['text'];dd[k]=r
    assert len(dd)==len(diagnostics)
    diffs=[r for r in found.values() if r['differences']]
    # smallest per differing field/outcome pair, retain actual original complete document separately if a difference exists.
    cl=defaultdict(list)
    for r in diffs:
        for key,delta in r['differences'].items():
            cl[(key,r['expected']['outcome'],r['actual']['outcome'])].append(r)
    groups=[]
    for k,rs in sorted(cl.items()):
        a=min(rs,key=lambda r:(r['doc_bytes'],r['bank'],r['id'],r['observer']))
        row=expect[a['bank'],a['id'],a['observer']]
        name=f'SMALLEST-DIFF-{len(groups)+1:02}-{a["id"]}.json'
        (D/name).write_bytes(row['data'])
        groups.append({'field':k[0],'expected_end':k[1],'actual_end':k[2],'size':len(rs),'smallest':name,'members':[[x['bank'],x['id'],x['observer']] for x in rs]})
    (D/'DIFFERENCES.json').write_text(json.dumps({'count':len(diffs),'groups':groups,'details':diffs},ensure_ascii=False,indent=2)+'\n')
    result={'required':len(expect),'attempted':len(found),'pass':len(found)-len(diffs),'pending':pending,'differences':len(diffs),
            'by_bank_observer':{'/'.join(k):dict(v) for k,v in tot.items()},'paid_totals_by_bank_observer':{'/'.join(k):v for k,v in debits.items()},
            'actual_diagnostic_groups':dict(Counter(r['text'] for r in dd.values())),
            'all_b14_expected_ids':sorted({r['id'] for r in found.values() if r['expected']['outcome']=='B14'}),
            'unexpected_refusals':[list(k) for k,r in found.items() if r['expected']['outcome']!='B14' and r['actual']['outcome'] in ('B14-candidate','pre-entry','unexpected-exit')],
            'unexpected_runs':[list(k) for k,r in found.items() if r['expected']['outcome']=='B14' and r['actual']['outcome'] in ('return','failure','work','construction')],
            'stdout_bytes':sum(r['actual']['record_bytes'] for r in found.values()),'max_stdout_bytes':max(r['actual']['record_bytes'] for r in found.values()),
            'sum_elapsed_s':round(sum(r['elapsed_s'] for r in found.values()),3)}
    (D/'NATIVE-SUMMARY.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
