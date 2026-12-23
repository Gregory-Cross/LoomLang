import json,sys; S,f=sys.argv[1:3]
r=json.load(open(f))['mutants']; M={m['id']:m for m in json.load(open(S+'/faults-ocaml/mutants.json'))}
T=sys.argv[3] if len(sys.argv)>3 else S+'/try'
sm={l.split('\t')[0] for l in open(T+'/SET.tsv') if l.split('\t')[1]=='small'}
k={i:set(x['kills']) for i,x in r.items()}; eq={i for i in M if M[i].get('equivalent')}
E3={i for i in k if any(x.startswith('E3.') for x in k[i])}
small={i for i in k if any(x.startswith('E4S/') and x[4:] in sm for x in k[i])}; large={i for i in k if any(x.startswith('E4S/') for x in k[i])}
print('all',len(k),'can never be shown',len(eq),'built',sum(x['built'] for x in r.values()),'small',len(small),'large',len(large),'E3',len(E3),'crash only',[i for i in r if r[i].get('crash_only')],'timeouts',sum(x['timeouts'] for x in r.values()))
for t,s in (('small misses',set(k)-small-eq),('large misses',set(k)-large-eq)):
    print(t,len(s)); [print('  ',i,'|',M[i]['what']) for i in sorted(s)]
print('E3 catches but not large',sorted(E3-large)); print('equivalent but caught',sorted(eq&(large|E3)))
