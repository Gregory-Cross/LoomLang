"""Fixed PRNG seed, no reader or author outputs used in draw selection."""
import random,json
R=random.Random(43219)
def draw(k):
    serial=0
    def site():
        nonlocal serial
        serial+=1;return 's'+str(serial)
    def lit(n):return ['lit',site(),n]
    def expr(depth,scope,small=False):
        s=site()
        choices=['lit','local','tuple','let','add','for','fail'] if depth else ['lit','local']
        if small:choices=['lit','local','tuple']
        o=R.choice(choices)
        if o=='lit':return [o,s,R.choice([0,1,2,3,5,7,15,[],[2],None])]
        if o=='local':return [o,s,R.choice(scope)]
        if o=='tuple':return [o,s,[expr(max(0,depth-1),scope)for _ in range(R.randrange(3))]]
        if o=='let':return [o,s,s+'.z',expr(depth-1,scope),expr(depth-1,scope+[s+'.z'])]
        if o=='add':return [o,s,expr(depth-1,scope),expr(depth-1,scope)]
        if o=='fail':return [o,s,expr(depth-1,scope)]
        n=lit(R.choice([0,1,2,3,[],None]))
        # Some counts are nested loops or adds; bounded small integer choices from generated source.
        if depth>1 and R.random()<.17:n=['local',site(),R.choice([b for b in scope if b=='x' or b.endswith('.x')])]
        mode=R.choice(['row','last']);seed=expr(depth-1,scope) if mode=='last' or R.random()<.5 else None
        return [o,s,n,seed,expr(depth-1,scope+[s+'.x']+([s+'.y'] if seed is not None else [])),mode]
    # Force a loop in all cases, including wrong kinds; counts sufficiently bounded.
    s=site();mode=R.choice(['row','last'])
    count=lit(R.choice([0,1,2,3,[],None])) if k%7 else ['local',site(),'x']
    seed=expr(1,['x'])if mode=='last' or R.random()<.4 else None
    root=['for',s,count,seed,expr(2,['x',s+'.x']+([s+'.y']if seed is not None else [])),mode]
    if k%31==0:root=['for',s,count,None,lit(0),'last']
    d=dict(id=f'd{k:04}',arg=R.choice([0,1,2,3,[],None]),root=root,grant=[R.randrange(161),R.randrange(25)])
    if k%5==0:d['select']=[s+'#turn',R.randrange(1,4)]
    if k%11==0:d['stop']=[s+'#turn',1,R.choice(['before','hold','commit'])]
    if k%19==0:d['select']=['bad',1]
    return d
def controls():
    # All-grant panel for these fixed programs; include primitive, wrong count, zero, nested, stop and failure.
    lit=lambda s,v:['lit',s,v]
    local=lambda s,b:['local',s,b]
    f=lambda s,n,seed,body,m:['for',s,n,seed,body,m]
    return [
      dict(id='empty-row',arg=0,root=f('l',local('n','x'),None,local('b','l.x'),'row')),
      dict(id='one-row',arg=1,root=f('l',local('n','x'),None,local('b','l.x'),'row')),
      dict(id='two-row',arg=2,root=f('l',local('n','x'),None,local('b','l.x'),'row')),
      dict(id='empty-last',arg=0,root=f('l',local('n','x'),lit('s',7),local('b','l.x'),'last')),
      dict(id='wrong-count',arg=[],root=f('l',local('n','x'),lit('s',7),local('b','l.x'),'row')),
      dict(id='seeded-row',arg=2,root=f('l',local('n','x'),lit('s',3),local('b','l.y'),'row')),
      dict(id='nested-outer-read',arg=2,root=f('l',local('n','x'),None,f('m',local('z','l.x'),None,local('b','l.x'),'row'),'row')),
      dict(id='failure',arg=1,root=f('l',local('n','x'),None,['fail','f',local('b','l.x')],'row')),
      dict(id='add',arg=1,root=f('l',local('n','x'),lit('s',1),['add','a',local('b','l.x'),local('c','l.y')],'last')),
    ]
if __name__=='__main__':
    from pathlib import Path
    p=Path('DRAWS.jsonl')
    p.write_text(''.join(json.dumps(draw(i),sort_keys=True,separators=(',',':'))+'\n' for i in range(2000)))
    Path('CONTROLS.json').write_text(json.dumps(controls(),indent=2)+'\n')
