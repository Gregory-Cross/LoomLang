"""Separate post-reveal root-only run. Does not modify the blind checker source."""
import collections,gzip,hashlib,json,pathlib,sys
import corpus,read_root,source_bind
r=corpus.root;out=corpus.out
records={}
for line in gzip.open(r/'compiler/m2/editions/E3/tests/records.jsonl.gz','rt'):
    n,o,t=json.loads(line);records[n,o]=t
expected={r['name']:r for r in map(json.loads,(r/'compiler/m2/editions/E3/tests/expected.jsonl').read_text().splitlines())}
counts=collections.Counter()
with (out/'root-panel-r2.tsv').open('w') as f:
    f.write('name\ttext_sha\tresult\treason\tlexical_roundtrip\tsource_bound_attempt	completed_record_siteevent_only\n')
    for p in sorted((r/'compiler/m2/editions/E3/tests/documents').glob('*.json')):
        raw=p.read_bytes()[:-1];name=p.stem
        try:d=json.loads(raw)
        except ValueError:continue
        if not corpus.no_rules(d):continue
        try:b=corpus.a1_emit.emit(raw,'production')[0];b=b.encode() if isinstance(b,str) else b
        except Exception:continue
        t=b.decode()
        try:
            v=read_root.parse(t);status='STRUCTURAL';reason='';roundtrip=read_root.g.print_back(v)==t
            if not roundtrip:raise ValueError('roundtrip')
            try:source='digest-'+str(source_bind.check(d,v))
            except Exception as e:source='UNVERIFIED '+str(e).replace('\n',' ')[:100]
            comparisons=[]
            for o in ('ordinary','linked-exact'):
                lines=[json.loads(x) for x in records.get((name,o),'').splitlines()]
                # Only compare completed paid site/event sequence if exact return.
                a=expected[name]['answers'][o]
                if a['ending']!='return' or not lines or lines[-1].get('kind')!='public-projection':continue
                assert corpus.h(records[name,o].encode())==a['sha256']
                if any(x.get('phase')!='Commit' for x in lines if x.get('kind')=='private-event'):continue
                actual=[(x['site'],x['event']) for x in lines if x.get('kind')=='private-event']
                
                comparisons.append(o+':'+str(actual==v['observed']))
            compare=','.join(comparisons) or 'NOT RUN: no completed sequence'
        except Exception as e:status='OUTSIDE';reason=str(e).replace('\n',' ')[:180];roundtrip=False;compare='NOT RUN';source='NOT RUN'
        counts['source',source]+=1;counts[status]+=1;counts[status,reason]+=1;counts['comparison',compare]+=1
        f.write('\t'.join(map(str,[name,corpus.h(b),status,reason,roundtrip,source,compare]))+'\n')
print(json.dumps([(str(k),v) for k,v in sorted(counts.items(),key=lambda x:str(x[0]))],indent=2))
