import runner,json
b=(runner.T/'starts/reader-15.json').read_bytes()
assert runner.H(b)=='4fa0852d5f219b3040f82da1a1d4c2ae3b7b0e527747f02327ea7ee848a37917'
with runner.slot():exe,info=runner.build('reader-15',b)
print(json.dumps(dict(id='reader-15',build=info)),flush=True)
if exe:
 with runner.slot():r=runner.run_pair(exe,b,'ordinary')
 print(json.dumps(dict(id='reader-15',observer='ordinary',mode='author-reader-supplement',result=r)),flush=True)
