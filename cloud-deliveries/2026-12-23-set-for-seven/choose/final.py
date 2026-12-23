"""final.py S OUT : what the finished set catches of both banks; writes one line for each fault. S is the scratch folder of this session"""
import json,sys; S,OUT=sys.argv[1:3]; sys.argv=['x',S]; sys.path[:0]=[S+'/w']
import kills; from collections import Counter
K,seen=kills.load(); C2=json.load(open(S+'/w/cfinal.json'))
small={l.split('\t')[0] for l in open('set/SET.tsv') if l.split('\t')[1]=='small'}; J=[json.loads(l) for l in open('set/starts.jsonl')]
sg={j['start']:kills.sig(j) for j in J}; print('documents never run on the changed evaluators:',len([n for n in sg if sg[n] not in seen['ml']]))
first={l.split('\t')[1].strip().split('/',1)[1] for l in open('list/SMALL-FIRST.txt') if '\t' in l}
rows=['side\tfault\tgroup\tnoticed by the first small set\tby the small set\tby the whole set\twhat\n']; T=Counter()
chosen=json.load(open(S+'/w/chosen-first.json')); names=[json.loads(l) for l in open(S+'/try/starts.jsonl')]; fs={kills.sig(j) for j,i in zip(names,chosen['large']) if i in set(chosen['small'])}
for side,bank in (('evaluator',S+'/faults-ocaml/mutants.json'),('compiled',S+'/faults-c/mutants.json')):
    for m in json.load(open(bank)):
        i=m['id']; k=K.get(('ml:' if side=='evaluator' else 'c:')+i,set())
        if side=='compiled': by={x[4:] for x in C2[i]['kills']}
        else: by={n for n in sg if sg[n] in k}
        f,a,b=len(fs&k),len(by&small),len(by); e='can never be seen' if m.get('equivalent') else ''
        rows.append(f"{side}\t{i}\t{m['group']}\t{f}\t{a}\t{b}\t{m['what']}\t{e}\n".replace('\t\n','\n')); T[side,'all']+=1; T[side,'never']+=bool(e); T[side,'first']+=f>0; T[side,'small']+=a>0; T[side,'large']+=b>0
        if not b and not e: print('missed by all',side,i,m['what'])
        elif not a and not e: print('missed by small',side,i,m['what'])
open(OUT,'w').write(''.join(rows)); print(dict(T))
