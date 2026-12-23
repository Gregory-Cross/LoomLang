import pathlib,json
P=pathlib.Path(__file__).resolve().parent
rows=[]
for file in ('RUNS.jsonl','LARGER-RUNS.jsonl'):
 if (P/file).exists():rows.extend(map(json.loads,(P/file).open()))
def line(r):
 x=r.get('expected',{});obs=r.get('result','—');price='/'.join(str(r[k])for k in ('W','C','E'))if 'W'in r else '—'
 return f"|{r['key']}|{r['status']}|{obs}|{price}|{x.get('W')}/{x.get('C')}/{x.get('E')}|{r['doc_bytes']}|{r['record_bytes']}|{r['record_lines']}|{r['elapsed_s']}|{r['peak_rss_kib']}|"
prefix="# Whole-program replay table\n\nSOURCE: exact current Linux image except profile (separate). Complete suffix projection and paid-event count/price matched prebound model only when MATCH; otherwise no pass. Record stream SHA and first/last100 hashes in JSONL. Time excludes shared slot wait; RSS child KiB.\n\n|Key|Status|Result|Actual W/C/E|Expected W/C/E|Input B|Record B|Lines|Seconds|RSS KiB|\n|---|---|---|---|---|---:|---:|---:|---:|---:|\n"
(P/'TABLE.md').write_text(prefix+'\n'.join(map(line,rows))+'\n')
for name in ('0423','0419'):
 rr=[x for x in rows if x['key'].startswith(name+'-')]
 q=P/('CORRECTED-'+name);q.mkdir(exist_ok=True)
 (q/'RUNS.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n'for x in rr))
 (q/'TABLE.md').write_text(prefix+'\n'.join(map(line,rr))+'\n')
