"""flags.py TOOLDIR SCAN_BASE SCAN_NEW : rows with two competing operands (stage2.flagged) in the new scan that the base scan doesn't have, by source text."""
import sys,collections,pathlib
sys.path.insert(0,sys.argv[1]); sys.dont_write_bytecode=True; import stage2
def get(d,k):
    c=collections.Counter(); rows=[r for r in stage2.rows((pathlib.Path(d)/f'{k}.tsv')) if stage2.flagged(r)]
    for r in rows:
        t=(pathlib.Path(d)/k/r['file']).read_bytes(); c[(r['file'],r.get('kind')+' ['+r['category']+']',t[r['start']:r['end']].decode())]+=1
    return c
for k in('regular','probe'):
    a,b=get(sys.argv[2],k),get(sys.argv[3],k); print(k,'flagged',sum(a.values()),'->',sum(b.values()),'new',sum((b-a).values()),'gone',sum((a-b).values()))
    for (f,kind,t),n in (b-a).items(): print('  +',f,kind,n,' '.join(t.split())[:230])
