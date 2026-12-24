import json,sys
d=json.load(open(sys.argv[1]))['program']['definitions']
# local charged events, including scalar helper body costs; recursive other helper bodies counted separately
def n(f,o):
 s=d[f]['sites'][o];op=s[0]
 if op in ['local','literal']:return 1
 if op=='prim':return 1+sum(n(f,t) for t in s[2])
 if op=='call':return 1+sum(n(f,t) for t in s[2])+(4 if s[1] in ['eq','lt','le'] else 0)
 if op=='get':return 1+n(f,s[1])+n(f,s[2])
 if op=='length':return 1+n(f,s[1])
 if op=='let':return n(f,s[1])+n(f,s[2])
 if op=='case_of':return n(f,s[1])+max([n(f,t) for _,t in s[3]]+([n(f,s[4])] if s[4] else [0]))
 raise ValueError(s)
for f,v in d.items():print(f,n(f,v['root']))
