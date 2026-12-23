import pathlib,re,sys,collections
p=pathlib.Path(sys.argv[1]);out=pathlib.Path(__file__).parent
# Unit is the peer's 92 numbered rows, not every subclause.
local=set('T01 T02 T03 T04 T05 T06 T07 T09 T11 S01 S02 S03 S04 S05 S06 S07 S10 S13 S14 S15 S16 S17 S18 S19 S20 S21 S22 S23 S24 S25 S26 S27 S28 S29 G01 G04 G05 G06 G21 G24 G26 G36 G37'.split())
global_=set('T08 T10 G14 G15 G28 G29 G38 G39 F07 F09 F10 F11 F12 F13'.split())
rows=[]
for line in p.read_text().splitlines():
 m=re.match(r"\| ([TSGF]\d\d) \| (.*?) \| (.*?) \| (.*?) \| (.*?) \|$",line)
 if not m:continue
 k,text,e1,e2,e3=m.groups();kind='SHAPE' if k in local else 'GLOBAL' if k in global_ else 'RELATION'
 loc={'T':'PI 16–19,67; json_in scan','S':'PI16–53,89–138,177–213; program.ml decode,node','G':'PI54–76,89–138,177–213; program.ml structure/check_call_scope','F':'PI54–76,112–138; program.ml pre-entry grounds'}[k[0]]
 rows.append((k,kind,text,e1,e2,e3,loc))
assert len(rows)==92,len(rows)
rows.sort(key=lambda x:(x[1],x[0]));(out/'RULES-SORTED.tsv').write_text('id\tclass\tpeer row summary\tE1\tE2\tE3\tsource cross-reference\n'+'\n'.join('\t'.join(x) for x in rows)+'\n')
print(collections.Counter(x[1] for x in rows))
