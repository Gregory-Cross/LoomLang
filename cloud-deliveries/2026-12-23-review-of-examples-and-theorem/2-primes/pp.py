import json,sys
d=json.load(open(sys.argv[1]))
print({k:v for k,v in d.items() if k!='definitions'})
def pp(D,s,i):
    x=D['sites'][s];k=x[0];t='  '*i;R=lambda z:pp(D,z,i)
    if k=='let': return 'let '+s+' = '+R(x[1])+'\n'+t+'in '+R(x[2])
    if k=='local': return x[1].split('.')[1]
    if k=='literal': return repr(x[1])
    if k=='prim': return x[1]+'('+', '.join(map(R,x[2]))+')'+(str(x[3:]) if len(x)>3 else '')
    if k=='case_of':
        o='case['+str(x[2])+'] '+R(x[1])
        for b in x[3]: o+='\n'+t+'  |'+str(b[0])+(str(b[2:]) if len(b)>2 else '')+' -> '+pp(D,b[1],i+2)
        if x[4] is not None:o+='\n'+t+'  |_ '+str(x[4])
        return o
    return k+'<'+', '.join(R(a) if isinstance(a,str) and a in D['sites'] else ('['+', '.join(R(b) if isinstance(b,str) and b in D['sites'] else json.dumps(b) for b in a)+']' if isinstance(a,list) else json.dumps(a)) for a in x[1:])+'>'
for n,D in d['definitions'].items():
    print('def',n,D['parameters'],{k:v for k,v in D.items() if k not in('parameters','sites','root')}); print('  '+pp(D,D['root'],1))
