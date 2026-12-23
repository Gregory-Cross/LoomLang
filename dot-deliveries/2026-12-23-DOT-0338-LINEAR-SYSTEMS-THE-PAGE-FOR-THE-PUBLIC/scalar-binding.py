import json,pathlib
q=pathlib.Path('q0338');src=next((q/'inputs/dot-deliveries').glob('*0317*'))/'starts/scalar-contradiction.json'
d=json.loads(src.read_bytes());d['batch']='record';d['start']='binding';d['context']['program']='scalar-certificate'
d['context']['descriptors']['canonical']='K0';d['context']['descriptors']['hash']='H0'
d['grant']={'W':10000000,'C':10000000}
d['pool']['v0013'][1]=['zero','rhs','v0012']
for n in (6,7):
 d['pool']['rhs']=n
 (q/'work/clean'/f'scalar-{n}.start.json').write_text(json.dumps(d,separators=(',',':'))+'\n')
