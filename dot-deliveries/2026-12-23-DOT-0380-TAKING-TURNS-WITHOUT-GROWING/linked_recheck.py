from native import *
import io
rows=json.loads((P/'LINKED-NATIVE-R0.json').read_text());pred={(r['key'],r['policy']):r for r in json.loads((P/'CONTROLS-MODEL.json').read_text())}
for r in rows:
 raw=(P/f"linked-{r['key']}-{r['policy']}.stdout").read_bytes();assert sha(raw)==r['stdout_sha256'];a=records(io.BytesIO(raw));m=pred[r['key'],r['policy']]['base'];q=a['projection'];old=r['status'];r['original_decoder_status']=old;r['status']='MATCH' if q.get('selected_debit')==r['expected_debit'] and q.get('available')==r['expected_available'] and a['trace']==m['trace'] and a['peak']==m['peak'] and r['exit']==0 and r['stderr_bytes']==0 else 'DIFF'
assert all(r['status']=='MATCH' and r['original_decoder_status']=='DIFF' for r in rows);(P/'LINKED-NATIVE.json').write_bytes(enc(rows));print('10/10 exact redecoded, same captured bytes; original nested-sample parser DIFF retained')
