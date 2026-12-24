"""Per-run compact replay table. '=' target means exact equal to model field."""
import pathlib,sys,json,collections
p=pathlib.Path(sys.argv[1]);root=pathlib.Path(sys.argv[2]);h='index\tobserver\tstart_sha256\tverdict\tmodel_exit\tmodel_bytes\tmodel_sha256\tref_exit\tref_bytes\tref_sha256\n';chunk=[h];size=len(h);i=1;cnt=collections.Counter()
for line in p.open():
 d=json.loads(line);cnt[d['verdict']]+=1
 m=d['model'];q=d['target'];keys=['exit','size','sha256'];fields=[d[k] for k in ['index','observer','start_sha256','verdict']]+[m.get(k,'-') for k in keys]+['=' if m.get(k)==q.get(k) else q.get(k,'-') for k in keys]
 s='\t'.join(map(str,fields))+'\n'
 if size+len(s)>85000:
  (root/f'FRESH-{i:03}.tsv').write_text(''.join(chunk));i+=1;chunk=[h];size=len(h)
 chunk.append(s);size+=len(s)
if len(chunk)>1:(root/f'FRESH-{i:03}.tsv').write_text(''.join(chunk))
print(cnt,'parts',i)
