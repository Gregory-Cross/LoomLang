"""Five independent hand-reader fixtures, not reference captures."""
import pathlib,json,sys,hashlib
q=pathlib.Path(sys.argv[1]);sys.path.insert(0,str(q/'inputs/compiler/m2/machine'));import a1_emit
out=q/'blind';out.mkdir(exist_ok=True)
for i in range(5):
 name=f'hand{i}';sites={f's{j}':['local','d.p'] if (i+j)%2==0 else ['literal','v'] for j in range(9)};sites['root']=['tuple',[f's{j}' for j in range(9)]]
 d=dict(batch='hand',start=name,context=dict(admission='A0',admission_map='M0',build='B0',descriptors=dict(canonical='K0',hash='H0',profile='a3a-pair'),export='b',program='P0',schedule='no-external-interruption',scope='serial-root'),pool={'u':i+2,'v':i+20},admissions={'h':'u'},offered=['h'],grant={'W':200,'C':20},declarations=[],selection=['d','root',1],builtin_pool=[],program=dict(entry='d',definitions={'d':dict(parameters=['p'],root='root',sites=sites)}))
 raw=(json.dumps(d,separators=(',',':'))+'\n').encode();c=a1_emit.emit(raw,'production')[0];(out/f'{name}.c').write_bytes(c);(out/f'{name}.json').write_bytes(raw)
 metadata={k:v for k,v in d.items() if k!='program'};metadata['observer']='ordinary';(out/f'{name}-offer.json').write_text(json.dumps(metadata,indent=2)+'\n')
print('five synthetic texts with 11 paid events and projection, offer metadata separate')
