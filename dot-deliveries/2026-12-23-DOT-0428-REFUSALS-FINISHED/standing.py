"""Standing test over paired table/reference outcomes, no input-ID exceptions."""
import json,re,sys,pathlib,collections
p=pathlib.Path(__file__).parent;RULES=json.loads((p/'LAX-RULES.json').read_text())
def classify(t,e,r=RULES):
 old=t['status'];ref=e['status'];want='PASS' if ref=='RUN' else ref
 if ref not in ('RUN','PRE','TOOL'):return 'FINDING/reference-incomplete'
 if old==want:
  if old!='PRE':return 'AGREE'
  rep=e.get('report') or {};code=rep.get('cause',rep.get('detail'))
  return 'AGREE' if code in r['report_aliases'].get(t['reason'],[]) else 'FINDING/different-report-reason'
 if old=='TOOL' or old=='PRE' and ref=='RUN':return 'FINDING/stronger-table-refusal'
 if old not in ('PASS','PRE'):return 'FINDING/table-incomplete'
 if ref=='PRE':
  rep=e.get('report') or {};code=rep.get('cause',rep.get('detail'))
  for name,codes in r['pre_omissions'].items():
   if code in codes:return 'LAX/'+name
 elif ref=='TOOL':
  for row in r['tool_omissions']:
   if re.fullmatch(row['pattern'],e.get('reason','').strip()):return 'LAX/'+row['id']
 return 'FINDING/unnamed-lax'
if __name__=='__main__':
 c=collections.Counter();findings=0
 for x in map(json.loads,open(sys.argv[1])):
  why=classify(x['new'],x['evaluator']);c[why]+=1
  if why.startswith('FINDING'):findings+=1
  if why!='AGREE':print(json.dumps(dict(id=x['id'],observer=x['observer'],table=x['new'],reference=x['evaluator'],classification=why),ensure_ascii=False,separators=(',',':')))
 print(json.dumps(c,sort_keys=True),file=sys.stderr)
 sys.exit(1 if findings else 0)
