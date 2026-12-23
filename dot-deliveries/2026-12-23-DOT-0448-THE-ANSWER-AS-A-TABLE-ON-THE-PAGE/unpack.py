"""Replay immutable expected archive; destination must not already exist."""
import pathlib,json,sys,hashlib,gzip,base64
D=pathlib.Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def decode(name):
 m=json.loads((D/name).read_text());pieces=[]
 for p in m['parts']:
  b=(D/p['path']).read_bytes();assert sha(b)==p['sha256'] and len(b)==p['bytes'];pieces.append(b)
 z=base64.b64decode(b''.join(pieces));assert sha(z)==m['gzip_sha256'];raw=gzip.decompress(z);assert sha(raw)==m['raw_sha256'] and len(raw)==m['raw_bytes'];return raw
def main(dest):
 d=pathlib.Path(dest);d.mkdir();rows=json.loads(decode('EXPECTED-ARCHIVE.json'));assert len(rows)==120
 logs=json.loads(decode('TRIALS-ARCHIVE.json'))
 (d/'TRIALS.jsonl').write_text(''.join(json.dumps(r,sort_keys=True)+'\n' for r in logs))
 index={(r['start'],r['observer']):r for r in logs}
 for x in rows:
  r=x['start'];ob=x['observer'];assert r.startswith('fixed') and ob in ('ordinary','linked-exact');b=json.dumps(x['document'],separators=(',',':'),ensure_ascii=False).encode();q=index[r,ob];assert sha(b)==q['input_sha256']
  (d/(r+'.json')).write_bytes(b)
  raw=base64.b64decode(x['record']);assert sha(raw)==q['new_sha256'];(d/(r+'-'+ob+'.jsonl')).write_bytes(raw)
 print('verified',len(rows),'start/observer streams and',len(logs),'trial rows')
if __name__=='__main__':main(sys.argv[1])
