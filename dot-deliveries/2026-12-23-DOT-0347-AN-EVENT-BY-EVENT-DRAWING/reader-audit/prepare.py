import json, pathlib, hashlib
root=pathlib.Path('q0347/inputs/dot-deliveries')
src=next(root.glob('*0337*'))
out=pathlib.Path('q0347-reader-marks')
cases=[
 ('funded-entry','tuple','entry',1,[1,0],[5,2]),
 ('refused-read','cut','read',1,[1,0],[4,1]),
 ('funded-absent','tuple','read',2,[0,0],[0,0]),
]
for name,prefix,occurrence,visit,debit,available in cases:
 rows=[json.loads(x) for x in (src/(prefix+'-linked-exact.jsonl')).read_text().splitlines()]
 for row in rows:
  row['start']=name
  if 'start_context' in row: row['start_context']['selection']=['d',occurrence,visit]
 rows[-1]['projection'].update(selected_debit=debit,available=available)
 (out/(name+'.jsonl')).write_text(''.join(json.dumps(row,sort_keys=True,separators=(',',':'),ensure_ascii=False)+'\n' for row in rows))
(out/'truncated.jsonl').write_bytes((out/'funded-entry.jsonl').read_bytes().rsplit(b'\n',2)[0]+b'\n')
