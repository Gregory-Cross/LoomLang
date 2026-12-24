"""Model-only complementary five counterexamples in exact JSON interpreter."""
import sys, pathlib,json,copy
s=pathlib.Path(__file__).with_name('ast_model.py').read_text()
exec(s[:s.index('for n in range(2,102):')])
s=pathlib.Path(__file__).with_name('panel.py').read_text()
exec(s[s.index('faults=['):s.index("if sys.argv[4]=='faults':")])
for name,d,o,rep,n,c in faults:
 mutant=copy.deepcopy(prog);mutant['program']['definitions'][d]['sites'][o]=rep
 x=[(n,case('claim',3,0,encode(c)))]
 a=call(prog,'check',x);b=call(mutant,'check',x)
 assert a!=yes and b==yes and not isprime(n),(name,a,b)
 print(json.dumps(dict(fault=name,definition=d,site=o,n=n,certificate=c,original=a,mutant=b,prime=isprime(n))))
