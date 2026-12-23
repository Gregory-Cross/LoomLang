import pathlib
p=pathlib.Path(__file__).parent
exec((p/'run-review.py').read_text().split('mode=sys.argv[1]')[0])
docs=json.load(open(p/'worst.json'))
with open(p/'worst-results.jsonl','w') as log:
 for d in docs:
  a,aa,ae=call(d,'original','ordinary') if d['start'].startswith('zero') else ({'status':'NOT RUN beyond tested bound'},b'',b'')
  b,bb,be=call(d,'repaired','ordinary')
  row={'start':d['start'],'original':a,'repaired':b}
  log.write(json.dumps(row,ensure_ascii=False)+'\n');log.flush()
  print(d['start'],a['status'],b['status'],b['time'],flush=True)
