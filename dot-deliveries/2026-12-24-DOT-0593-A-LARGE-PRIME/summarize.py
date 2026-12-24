from pathlib import Path
import json
p=Path(__file__).resolve().parent
rows=[json.loads(l) for f in ('run-a.jsonl','run-b.jsonl') for l in (p/f).read_text().splitlines()]
fmt=lambda n:f'{n:,}'
lines=['# Actual runs on Linux by Dot','', '|Case|D; L/I/R|Grant W/C|Paid W/C|Record bytes|Max line B|Child s|Result/status|','|---|---|---:|---:|---:|---:|---:|---|']
for x in rows:
 D,route,L,I,R=x['size'];g='/'.join(map(fmt,x['grant']));paid='/'.join(map(fmt,x['paid']))
 if not x['complete']:paid='PREFIX '+paid
 result=x['result'] if x['complete'] else f"{x['reason']}, exit{x['exit']}"
 lines.append('|'+ '|'.join([x['id'],f'{D};{L}/{I}/{R}',g,paid,fmt(x['record_bytes']),fmt(x['max_line_bytes']),f"{x['elapsed_child']:.3f}",result])+'|')
complete=[x for x in rows if x['complete']]
assert all(all(a<=b for a,b in zip(x['paid'],x['grant'])) for x in complete)
assert all(x['matches_expected'] for x in complete)
lines+=['',f'{len(complete)}/{len(rows)} executions complete. All completed expected yes/nonyes predicates match; all completed paid pairs within proved grant. A truncated prefix is not completion.']
(p/'TABLE.md').write_text('\n'.join(lines)+'\n')
f={int(l.split()[0]):[int(i) for i in l.split()[1:]] for l in (p/'FORECAST.tsv').read_text().splitlines()}
lines=['# Frozen forecast versus actual positive runs','', '|digits|Frozen point W/C|Frozen rep. allowance W/C|Frozen record B|Actual proved allowance W/C|Actual paid W/C|Actual record B|Status|','|---:|---:|---:|---:|---:|---:|---:|---|']
for x in rows:
 if x['id'][0]!='p' or not x['id'][1:].isdigit():continue
 d=int(x['id'][1:]);D,w,c,bw,bc,n,bytes_=f[d]
 pair=lambda a,b:f'{a:,}/{b:,}'
 paid=pair(*x['paid']);actualbytes=fmt(x['record_bytes'])
 if not x['complete']:paid='prefix '+paid;actualbytes='prefix '+actualbytes
 lines.append('|'+ '|'.join([str(d),pair(w,c),pair(bw,bc),fmt(bytes_),pair(*x['grant']),paid,actualbytes,'complete' if x['complete'] else x['reason']])+'|')
lines+=['','Representative formula assumed L=4,I=3,R=6 and maximal width at target decimal digits; actual tree counts differ. Only actual per-certificate bound is the proved allowance for these starts. Point paid and byte estimates are extrapolation, not proof. P200 has no final price or record length.']
(p/'COMPARISON.md').write_text('\n'.join(lines)+'\n')
print(len(rows),len(complete),sum(x['expected_yes'] and x['complete'] for x in rows),sum(not x['expected_yes'] and x['complete'] for x in rows))
