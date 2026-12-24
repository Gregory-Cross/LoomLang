"""Read explicitly bound patch additions as bytes; don't apply stale old-price patch."""
import pathlib,hashlib,csv,json,sys
r=pathlib.Path(sys.argv[1]);p=next(r.glob('inputs/cloud-deliveries/*what-tests-miss/patches/18-what-tests-miss.patch'))
out=r/'work';h=lambda b:hashlib.sha256(b).hexdigest()
def additions(suffix):
 active=False;ls=[]
 for l in p.read_bytes().split(b'\n'):
  if l.startswith(b'diff --git '):active=l.endswith(suffix.encode())
  elif active and l.startswith(b'+') and not l.startswith(b'+++'):ls.append(l[1:]+b'\n')
 return ls
starts=additions('/tests/starts.jsonl');setlines=additions('/tests/SET.tsv');exp=additions('/tests/expected.tsv')
# old new items append; use exact SET SHA to match (not JSON parsing malformed controls)
srows=[l.decode().rstrip('\n').split('\t') for l in setlines]
srows=[x for x in srows if len(x)==8 and len(x[-1])==64]
by={h(b):b for b in starts};ordered=[]
for v in srows:
 if v[-1] in by:ordered.append((v,by[v[-1]]))
assert len(ordered)==272 and len({v[0] for v,b in ordered})==272,(len(starts),len(srows),len(ordered))
(out/'added-starts.jsonl').write_bytes(b''.join(b for v,b in ordered))
(out/'added-set.tsv').write_text('name\tset\tfrom\tkey\tsection\tfact\tkeys\tsha256\n'+''.join('\t'.join(v)+'\n' for v,b in ordered))
# write private expected old added digests for comparison only.
names={v[0] for v,b in ordered};(out/'added-expected.tsv').write_bytes(b'name\tobserver\texit\tbytes\tsha256\n'+b''.join(l for l in exp if l.split(b'\t')[0].decode() in names))
print('exact added',len(ordered),'raw extracted',len(starts),'set rows',len(srows),'old expected added',sum(l.split(b'\t')[0].decode() in names for l in exp),'start digest',h((out/'added-starts.jsonl').read_bytes()))
