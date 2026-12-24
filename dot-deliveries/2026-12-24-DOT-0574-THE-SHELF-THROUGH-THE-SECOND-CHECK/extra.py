import importlib.util,pathlib,sys,json
sp=importlib.util.spec_from_file_location('shelf_check',pathlib.Path(__file__).parent/'shelf-check.py');s=importlib.util.module_from_spec(sp);sp.loader.exec_module(s)
q=s.q; path=next((q/'inputs/dot-deliveries').glob('*0568*'))
rows=[r for r in json.loads((path/'CASES.json').read_bytes()) if r['cohort']=='primary' and not r['id'].startswith('example')]
r=rows[int(sys.argv[2])]
k=r['program'];t=json.loads((path/'programs'/f'{k}.json').read_bytes());kind={'08':'prime','09':'shortest','10':'pell','12':'polynomial'}[k]
d,b,c=s.shelf.make_start(t,kind,r['input']);d['context']['descriptors']['profile']='a4-pair';b=s.shelf.raw(d)
s.get=lambda *_:(d,b,c)
print(json.dumps(s.run(k,r['id'],'4',sys.argv[3]),ensure_ascii=False),flush=True)
