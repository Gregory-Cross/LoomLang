import sys,json,os
S=sys.argv[1]; sys.path.insert(0,S+'/out/1-records')
import desk, account
E3=S+'/repo/compiler/m2/editions/E3/'
b=json.load(open(E3+'byte-cases.json')); bad=0
for r in b['reports']:
    bad+= desk.answer(json.dumps(r['offer'],ensure_ascii=False).encode(),r['observer'])[2]!=r['expected_line']
for r in b['interruptions']:
    L=desk.answer(json.dumps(r['offer'],ensure_ascii=False).encode(),r['observer'])[2].split('\n')
    ok=L[-2]+'\n'==r['expected_projection_line']
    ev=[json.loads(l) for l in L if '"HostStop"' in l]
    ok&= len(ev)==1 and ev[0]['terminal']['stop']==r['terminal_stop'] and sorted(ev[0]['terminal'])==sorted(r['terminal_keys']) and ev[0]['holds_released']==r['full_hold_released']
    ok&= sum('"rule-selection"' in l for l in L)==r['rule_selection_lines']
    bad+=not ok
print('byte cases different',bad,'of',len(b['reports'])+len(b['interruptions']))
c=json.load(open(E3+'checks.json')); k=0;n=0
for f,v in [(v['file'],v) for v in c['examples'].values()]+[('derived/%s.json'%a,v) for a,v in c['derived_predictions'].items()]:
    e,x,t,w=desk.answer(open(E3+f,'rb').read().rstrip(b'\n'),'linked-exact'); n+=1
    o=v.get('outcome') or v['status']; o={'work':'cut-work','construction':'cut-construction','W':'cut-work','tool-error':'screen','pre-entry':'report'}.get(o,o)
    ok=e==o
    if t and e!='report':
        L=[json.loads(l) for l in t.rstrip("\n").split("\n")]; p=L[-1]['projection']; q=[l for l in L if l['kind']=='private-event'][-1]
        ok&= q['committed_pair']==v['paid'] and [p['selected_debit'],p['available']]==v['linked']
        if e=='return' and type(v['result'])!=list: ok&= p['result']==v['result']
        if 'last' in v: ok&= q['committed_prefix_after']+(e!='return' and e.startswith('cut'))==v['count']
    if not ok: k+=1; print(f,e,o,v)
print('checks.json different',k,'of',n)
D=S+'/clean/set/documents/'; z=0
import gzip; F=[json.loads(l) for l in gzip.open(S+'/out/1-records/facts163.jsonl.gz','rt')]
for f in F:
    e,x,t,w=desk.answer(desk.load(D+f['name']+'.json'),f['observer'])
    ok= x==f['exit'] and (e==f['ending'] or e.startswith('cut') and f['ending']=='cut')
    if 'log' in f:
        L=[json.loads(l) for l in t.rstrip("\n").split("\n")]; ev=[l for l in L if l['kind']=='private-event']
        g=[l for l in f['log'] if 'debit' in l]
        ok&= [[l['site'],l['visit'],l['activation'],l['event_debit'],l['settled']] for l in ev if l['debit_attempted']]==[[l['site'],l['visit'],l['activation'],l['debit'],l['after']] for l in g]
    if not ok: z+=1; print(f['name'],e,f['ending'])
print('against first freeze different',z,'of',len(F))
