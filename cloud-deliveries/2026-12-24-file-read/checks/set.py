"""page.py on the 895 documents of edition 4's set: an answer needs a meaning; which refusals are document errors?"""
import sys,os,collections
R=sys.argv[1]; sys.path.insert(0,os.path.dirname(__file__)); import page
T=R+'/compiler/m2/editions/E4/tests/'
ex=[l.rstrip('\n').split('\t') for l in open(T+'expected.tsv',encoding='utf-8')]
print(ex[0]); d={}
for r in ex[1:]: d.setdefault(r[0],{})[r[1]]=r[2]
import json
c=collections.Counter(); rules=collections.Counter(); docs=open(T+'starts.jsonl','rb').read().split(b'\n')[:-1]
names=[l.split('\t')[0] for l in open(T+'SET.tsv',encoding='utf-8')][1:]
for n,b in zip(names,docs):
    try: page.says(b+b'\n'); v='says'
    except page.Bad as e: v='bad'; rules[str(e)]+=1
    c[v,d[n]['ordinary'],d[n]['linked-exact']]+=1
    if v=='bad' and '0' in d[n].values(): print('PART',n)
print(len(docs),len(names),dict(c)); print(dict(rules))
