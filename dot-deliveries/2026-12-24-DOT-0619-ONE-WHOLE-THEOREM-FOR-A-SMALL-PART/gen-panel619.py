"""Bind frozen natural arithmetic starts, generate kernel equalities; no native events."""
import json,hashlib,pathlib,sys
p=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2]);data=json.loads((p/'FORECAST.json').read_text())
q=lambda s:json.dumps(s,ensure_ascii=False)
s=['import Controls619','namespace LoomE4.SmallText619','set_option maxRecDepth 10000','set_option maxHeartbeats 20000000',
'def rootDebit (o : Outcome) : Pair := match o.trace.find? (fun e=>decide (e.site=s "r")) with | some e=>⟨e.work,e.cons⟩ | none=>⟨0,0⟩',
'def cause (o : Outcome) : String := match o.result with | .interrupted i _=>i.cause | _=>""']
for i,row in enumerate(data):
 f=p/'starts'/(row['name']+'.json');raw=f.read_bytes();assert hashlib.sha256(raw).hexdigest()==row['sha256'];d=json.loads(raw)
 decl=d['program']['definitions']['d'];assert decl['root']=='r' and decl['parameters']==['p'] and decl['sites']['r']==['prim','add',['a','b']]
 def leaf(k):
  v=decl['sites'][k]
  if v==['local','d.p']:return f'.input (s {q(k)})'
  assert v[0]=='literal';return f'.literal (s {q(k)}) {d["pool"][v[1]]}'
 name=f'p{i:02}';k=d['grant'];sched=d['context']['schedule']
 if sched=='no-external-interruption':sig='none'
 else:
  _,site,visit=sched['selection'];after={'before-quote':'beforeQuote','hold':'hold','commit':'commit'}[sched['after']];sig=f'some ⟨s {q(site)},{visit},.{after},{q(sched["cause"])}⟩'
 g=f'⟨{k["W"]},{k["C"]}⟩';x=d['pool']['x'];s.append(f'def {name}:Source := ⟨"d",s "r",{leaf("a")},{leaf("b")}⟩')
 s.append(f'def r{i:02}:Outcome := {name}.text.run ({sig}) {x} {g}')
 s.append(f'theorem step_match{i:02}: runFor {name}.program ({sig}) 40 (start (.nat {x}) {g})=some r{i:02} := by rfl')
 s.append(f'theorem forecast{i:02}: total r{i:02}.trace=⟨{row["paid"][0]},{row["paid"][1]}⟩ ∧ r{i:02}.trace.length={row["count"]} ∧ r{i:02}.bal=⟨{row["available"][0]},{row["available"][1]}⟩ ∧ rootDebit r{i:02}=⟨{row["selected_debit"][0]},{row["selected_debit"][1]}⟩ ∧')
 result=row['result']
 if 'result' in result: s.append(f' code r{i:02}.result={result["result"]+1} := by decide +kernel')
 elif 'axis' in result['stop']:s.append(f' cutCode r{i:02}.result={1 if result["stop"]["axis"]=="work" else 2} := by decide +kernel')
 else:s.append(f' cause r{i:02}={q(result["stop"]["cause"])} := by decide +kernel')
s.append('end LoomE4.SmallText619')
out.write_text('\n'.join(s)+'\n')
print(len(data),'forecast and runFor checks')
