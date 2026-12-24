import importlib.util,pathlib,sys,json
p=pathlib.Path(__file__).parent/'safe-native.py';s=importlib.util.spec_from_file_location('safe_native',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
d=next(x for x in json.loads((m.q/'delivery/STARTS.json').read_bytes()) if x['start']==sys.argv[2]);m.compile_case(d,[])
