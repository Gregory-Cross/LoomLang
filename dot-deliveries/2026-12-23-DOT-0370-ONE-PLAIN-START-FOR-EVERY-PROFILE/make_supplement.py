"""Supplement frozen after first runs, before second; preserves original panel."""
import pathlib,json,copy
P=pathlib.Path(__file__).parent
rows=[r for p in sorted(P.glob('STARTS-*.json')) for r in json.loads(p.read_text())]
out=[]
for row in rows:
 d=row['start']
 if 'reading' not in d:continue
 x=copy.deepcopy(row);d=x['start'];d['start']+='-statement';x['id']=d['start'];d['fixture_key']='PANEL/'+d['start']+'@synthetic';d['statement']=None
 x['why']='SOURCE program.ml 1036–1048 requires statement even when null; first panel omitted. Preserve expectation except foreign metered routes still unresolvable.'
 out.append(x)
# One difference at a time: canonical B8 case passed; bare B8 is an alternate route. Test independent effects of removing builtin field, fixture, mode, with plain natural.
source=next(x for x in rows if x['id']=='b8-pair-local')
for tag,remove in [('no-fixture',['fixture_key']),('no-builtin',['builtin_pool']),('bare-mode',['builtin_pool','fixture_key']),('bare',['builtin_pool','fixture_key','admission_mode']),('bare-qualified',['builtin_pool','admission_mode'])]:
 x=copy.deepcopy(source);d=x['start'];x['id']=d['start']='b8-supp-'+tag
 if 'builtin_pool' in remove:d['pool']={'n':2}
 for k in remove:d.pop(k,None)
 if 'fixture_key' in d:d['fixture_key']='PANEL/'+d['start']+'@synthetic'
 x['expect']='return';x['why']='INFERENCE observed route-bare accepts; test discriminator and fixture-field requirements independently. no-fixture predicted tool if decode requires qualified key.'
 if tag=='no-fixture':x['expect']='tool'
 out.append(x)
# B8 bare compare spelling unsupported, despite row table.
for op in ('compare','divmod'):
 x=copy.deepcopy(next(r for r in rows if r['id']=='b8-pair-'+op));d=x['start'];x['id']=d['start']='b8-supp-bare-'+op
 for k in ('builtin_pool','fixture_key','admission_mode'): d.pop(k)
 d['pool']={'n':2,'one':1};x['expect']='tool';x['why']='SOURCE node decoder program.ml 651 accepts prim only with builtin route (or E3/fueled)'
 out.append(x)
for i in range(0,len(out),40):(P/f'SUPPLEMENT-{i//40:02}.json').write_text(json.dumps(out[i:i+40],ensure_ascii=False,indent=1)+'\n')
print(len(out))
