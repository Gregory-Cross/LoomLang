from pathlib import Path as P
import json,statistics,collections,sys
d,w=map(P,sys.argv[1:])
tab=['# Exact top-level private-event member accounting (SOURCE)','', 'Members include quoted UTF-8 key, colon and exact compact value bytes; punctuation outside members is reconciled independently. Equal means byte-identical member present in the immediately preceding private event. Python encode ns is the measured independent compact encoding proxy (not C member time).','']
for p in [d/'PRIOR-WITNESS-MEMBERS.jsonl', d/'MEMBERS.jsonl']:
 if not p.exists():continue
 for l in p.read_text().splitlines():
  r=json.loads(l);tab.extend([f"## {r['source']}: {r['events']} events, {r['raw_event_bytes']} bytes, {r['structural_bytes']} braces/comma/LF bytes",f"Identical-to-previous member text: {sum(x[6] for x in r['members'])} bytes; not a permissible byte-preserving omission.",'| Member | Occurrences | Exact bytes | Python encode ms | prior present | identical prior | repeated bytes |','|---|---:|---:|---:|---:|---:|---:|'])
  for a in r['members']:tab.append(f'| {a[0]} | {a[1]} | {a[2]} | {a[3]/1e6:.3f} | {a[4]} | {a[5]} | {a[6]} |')
  tab.append('')
(d/'MEMBERS.md').write_text('\n'.join(tab)+'\n')
