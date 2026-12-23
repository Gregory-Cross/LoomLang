"""Summaries from immutable ledgers, no inflated passes."""
import pathlib,json,collections,sys
Q=pathlib.Path(sys.argv[1]);D=Q/'delivery'
def lines(n):return list(map(json.loads,(Q/(n+'.jsonl')).open()))
def stats(rows):
 out=[]
 for k in sorted({r['kind']for r in rows}):
  a=[r for r in rows if r['kind']==k];old=[sum(r['old']['cost'][j]for r in a) for j in range(3)];new=[sum(r['new']['cost'][j]for r in a) for j in range(3)]
  out.append(dict(kind=k,pairs=len(a),old=old,new=new,old_agrees=sum(r['old_agrees']for r in a),same_answer=sum(r['same_answer']for r in a),new_loses=sum(r['new']['cost'][0]>r['old']['cost'][0]for r in a)))
 return out
summary={k:stats(lines(k))for k in ('library','checkers')}
summary['native']={}
for domain in ('library','checkers'):
 r0=lines('native-'+domain);r1=lines('native-r1-'+domain)
 key=lambda r:(r['kind'],r['id'],r['edition'])
 final={key(r):r for r in r0};final.update({key(r):r for r in r1})
 sched=json.loads((Q/('native-'+domain+'-scheduled.json')).read_text())
 pending=[r for r in sched if key(r) not in final or not final[key(r)]['match']]
 (D/('NATIVE-'+domain.upper()+'-OPEN.json')).write_text(json.dumps(pending,indent=1)+'\n')
 summary['native'][domain]={'R0':len(r0),'R0_matches':sum(r['match']for r in r0),'R1':len(r1),'R1_matches':sum(r['match']for r in r1),'scheduled':len(sched),'final_rows':len(final),'final_matches':sum(r['match']for r in final.values()),'final_open':len(pending),'faults':dict(collections.Counter(r['fault'] or 'diagnostic'for r in final.values()if not r['match'])),'matches_by_edition':dict(collections.Counter(r['edition']for r in final.values()if r['match']))}
for p in ('native-forecast','primitive'):
 x=lines(p)+lines(p+'-continuation');summary[p]={'attempts':len(x),'matches':sum(r['match']for r in x),'nonmatches':[dict(id=r['key'],fault=r['fault'],diagnostic=r['diagnostic'],expected=r['expected_cost'],paid=r['paid'])for r in x if not r['match']]}
(D/'SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps({'native':summary['native'],'native-forecast':summary['native-forecast'],'primitive':summary['primitive']},indent=2))
