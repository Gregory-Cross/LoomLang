import json,sys,re,lzma; from collections import Counter; S=sys.argv[1]; sys.set_int_max_str_digits(0)
d=json.load(open(S+'/w/compiled.json'))['by_start']; e=json.load(open(S+'/w/compiled-fix.json'))['by_start']
def f(t):
    if isinstance(t,dict): t=' / '.join(sorted({f(v) for v in t.values()}))
    return re.sub(r': d\.\w+$','',t)
small={l.split('\t')[0] for l in open('set/SET.tsv') if l.split('\t')[1]=='small'}
out=['name\tset\tclass\twith the correction\tgate as it is\tgate with three forms\twhy\n']; C=Counter()
for l in open('set/starts.jsonl'):
    n=json.loads(l)['start']; x=d['E4S/'+n]; y=e['E4S/'+n]; g=x['gate']; w='small' if n in small else 'large only'
    r=lambda z:'refused by both' if z['class']=='refused' and z.get('evaluator_refuses',True) else z['class']
    out.append('\t'.join([n,w.split()[0],r(x),r(y),f(g['as_it_is']),f(g['with_optional_three_forms']),x.get('why') or ''])+'\n'); C['class',w,r(x),r(y)]+=1
    for k in ('as_it_is','with_optional_three_forms'): C['gate',k,w,f(g[k])]+=1
open('compiled/COMPILED.tsv','w').write(''.join(out)); [print(v,k) for k,v in sorted(C.items(),key=str)]
m=R=P=0
for l in open('set/starts.jsonl'):
    for v in json.loads(l)['pool'].values():
        m=max(m,v.bit_length() if isinstance(v,int) else v[1] if v[0]=='natural' else 0)
for l in lzma.open('set/records.jsonl.xz','rt'):
    t=json.loads(l)[2]; R=max([R]+[len(a) for a in re.findall(r'"binary_digits":"(\d+)"',t)]); P=max([P]+[int(a) for a in re.findall(r'"requested":\[(\d+)',t)])
print('operand digits',m,'result digits',R,'price bits',P.bit_length())
