import pathlib,sys,json
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent));import notation as N
p=pathlib.Path(sys.argv[1]);text=(p/'delivery/import-example.loom').read_text();lib=next((p/'inputs/dot-deliveries').glob('*0361*/LIBRARY.json'))
for k,t,l in [('bad hash',text.replace(N.sha(lib.read_bytes()),'0'*64),lib),('bad pool',text.replace('const one 1','const one 2'),lib),('non-tail again','entry f\nconst one 1\ndef f(x) root sum\na = read x\nb = again(a)\nc = literal one\nsum = add(b,c)\nend\n',None)]:
 try:N.parse(t,l);print(k,'ACCEPTED');raise AssertionError(k)
 except N.Error as e:print(k,'REFUSED',str(e))
g,mp,d=N.parse('entry main\nconst input_value 9\ndef main(x) root a\na = read x\nend\n')
s=N.start(g,d,5,10,10);assert s['pool']['input_value']==9 and s['pool'][s['admissions']['input']]==5;print('input collision distinct label',s['admissions'])
