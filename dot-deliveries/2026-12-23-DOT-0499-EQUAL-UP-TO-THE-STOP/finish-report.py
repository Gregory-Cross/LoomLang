import pathlib,json,hashlib,datetime,subprocess
p=pathlib.Path(__file__).resolve().parent
subprocess.run(['python',str(p/'redact-summary.py')],check=True)
subprocess.run(['python',str(p/'summarize.py')],check=True)
s=json.loads((p/'summary.json').read_text())
with (p/'REPORT.md').open('a') as f:
 f.write('\n## Final counts (SOURCE: summary.json)\n')
 for n,v in s.items():
  f.write(f'\n- {n}: {v["rows"]} observer rows; {v["draws"]} distinct draws. Largest conditional frame {v["frame_max_plus_8"]} bytes.\n')
  for row in v['summary']:f.write(f'  - {row["tag"]}: {row["count"]} rows; equality {row["equal"]}; exit pair {row["ref_exit"]}/{row["native_exit"]}.\n')
 f.write('\nInitial and corrected passes are not pooled as independent evidence. Nonzero exit pairs are not successes. Full raw event bodies not published.\n')
with (p/'HANDOFF.md').open('a') as f:f.write('\nStarted '+(p/'START.utc').read_text().strip()+'; finished '+datetime.datetime.now(datetime.timezone.utc).isoformat()+'\n')
files=[]
for a in sorted(p.iterdir()):
 if a.name!='OUTPUT_BINDINGS.json' and a.is_file():
  b=a.read_bytes();files.append({'path':a.name,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
(p/'OUTPUT_BINDINGS.json').write_text(json.dumps({'files':files},indent=2)+'\n')
