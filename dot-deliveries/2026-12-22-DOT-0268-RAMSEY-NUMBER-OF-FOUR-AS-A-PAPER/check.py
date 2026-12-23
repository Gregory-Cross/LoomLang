"""Independent desk checker. Does not import model.py or traverse cliques.
Direct combinations test the six pair conditions. Separately audits the
candidate trees, catalogue, B14 syntax and summed model row counts.
"""
from pathlib import Path
import hashlib
import itertools
import json
from collections import defaultdict
HERE=Path(__file__).resolve().parent

# Exact sealed source inputs (optional if replayed with only delivery folder).
manifest=json.loads((HERE/'INPUT_BINDINGS.json').read_bytes())
inputs=HERE.parent/'inputs'
if inputs.is_dir():
    for inp in manifest['files']:
        assert hashlib.sha256((inputs/inp['path']).read_bytes()).hexdigest()==inp['sha256']
    print('sealed source SHA-256 checks:',len(manifest['files']))
else: print('Source files not supplied to replay; source hash checks skipped.')

def load_start(colour):
    b=(HERE/f'{colour}-start.json').read_bytes()
    assert b.endswith(b'\n') and b.count(b'\n')==1 and b'\\' not in b
    def obj(items):
        assert len(dict(items))==len(items)
        return dict(items)
    doc=json.loads(b,object_pairs_hook=obj)
    assert set(doc)==set('batch start context pool admissions offered grant declarations program selection builtin_pool'.split())
    assert doc['context']['descriptors']['profile']=='a3b-pair'
    assert doc['context']['scope']=='serial-root' and doc['context']['export']=='b'
    assert doc['context']['schedule']=='no-external-interruption'
    assert doc['selection']==['main','entry',1] and doc['offered']==['input']
    assert doc['declarations']==[['list',2]]
    choice={'option':2,'order':3,'truth':2,'list':2}
    pool=doc['pool']; active=set(); decoded={}; roots=[]
    def decode(r):
        if r in decoded:return decoded[r]
        assert r not in active and r in pool
        active.add(r); v=pool[r]
        if type(v)==int: assert v>=0; w=('nat',v)
        elif v[0]=='tuple':w=('tuple',tuple(decode(c) for c in v[1]))
        else:
            assert v[0]=='case' and choice[v[1]]==v[2] and 0<=v[3]<v[2]
            w=('case',v[1],v[3],decode(v[4]))
        active.remove(r); decoded[r]=w;return w
    for label in pool:decode(label)
    assert len(set(decoded.values()))==len(pool)
    assert all(x in pool for x in doc['builtin_pool'])
    graph=decode(doc['admissions']['input']);assert graph[0]=='tuple'
    assert len(graph[1])==17
    G=[]
    for row in graph[1]:
        assert row[0]=='tuple' and len(row[1])==17
        assert all(t[0]=='nat' and t[1] in (0,1) for t in row[1]);G.append([t[1] for t in row[1]])
    D=doc['program']['definitions']; assert len(D['main']['parameters'])==1
    reached_defs=set(); reachable_sites=0
    def identifier(s):assert s and '.' not in s and s!='entry'
    for d,f in D.items():
        identifier(d);sites=f['sites']; params=f['parameters'];visited=set()
        for p in params:identifier(p);assert p not in sites
        assert len(set(params))==len(params) and params
        for o in sites:identifier(o)
        def screen(p):
            while sites[p][0]=='let':p=sites[p][2]
            assert sites[p][0]!='case_of',('B14',d,p)
        def visit(o,scope):
            assert o not in visited; visited.add(o)
            kind,*a=sites[o]
            children=[]
            if kind=='local': assert a[0] in scope
            elif kind=='literal':assert a[0] in pool
            elif kind=='call':
                assert a[0] in D and len(a[1])==len(D[a[0]]['parameters'])>0
                # At every ready argument, a paid expression (not merely an
                # analysis subject or structural let) supplies the witness.
                assert all(sites[x][0] in ('local','literal','call','prim','get','length','case','tuple') for x in a[1])
                children=a[1]
            elif kind=='prim':assert a[0] in ('add','sub','compare') and len(a[1])==2;children=a[1];[screen(x) for x in children]
            elif kind in ('get','length'):children=a;[screen(x) for x in children]
            elif kind=='let':
                visit(a[0],scope);visit(a[1],scope|{d+'.'+o})
            elif kind=='tuple':children=a[0]
            elif kind=='case':assert a[0] in choice and 0<=a[1]<choice[a[0]];children=[a[2]]
            elif kind=='case_of':
                visit(a[0],scope);assert a[1] in choice
                ordinals=[j for j,_ in a[2]]; assert len(set(ordinals))==len(ordinals) and all(0<=j<choice[a[1]] for j in ordinals)
                if a[3] is None:assert set(ordinals)==set(range(choice[a[1]]))
                for p,(_,body) in enumerate(a[2]):visit(body,scope|{d+'.'+o+'.b'+str(p)})
                if a[3] is not None:visit(a[3],scope)
            else: raise AssertionError(kind)
            for x in children:visit(x,scope)
        visit(f['root'],{d+'.'+p for p in params})
        assert visited==set(sites);reachable_sites+=len(visited)
    print(colour,'candidate tree schema:',len(D),'definitions',reachable_sites,'sites; B14 operand shape and catalogue checked; NOT admission')
    return b,G

price=json.loads((HERE/'model-prices.json').read_bytes())
Gs={}
for colour in ('red','blue'):
    b,G=load_start(colour); Gs[colour]=G
    p=price[colour]
    assert len(b)==p['candidate_start_bytes'] and hashlib.sha256(b).hexdigest()==p['candidate_start_sha256']
    for u,v in itertools.product(range(17),repeat=2):
        # Do not share the model's set of residues or adjacency construction.
        # Verify by existential test against every nonzero root separately.
        square=any((z*z+u-v)%17==0 for z in range(1,17))
        expected= int(u!=v and (square if colour=='red' else not square))
        assert G[u][v]==expected
    counts={};first_triangle=None;quartets=0
    for k in range(5):
        c=0
        for S in itertools.combinations(range(17),k):
            # Six matrix reads on every 4-set, no filtering or pruning.
            checks=[G[x][y] for x,y in itertools.combinations(S,2)]
            if k==4:quartets+=1;assert len(checks)==6
            if all(checks):
                c+=1
                if k==3 and first_triangle is None:first_triangle=S
        counts[k]=c
    assert counts=={0:1,1:17,2:68,3:68,4:0} and quartets==2380
    assert p['ordinary_content_model']==1 and p['largest_clique_model']==3
    assert {int(k):v for k,v in p['clique_visits_by_size'].items()}=={k:counts[k] for k in range(4)}
    # Independent elementary row-count derivation from Q, X, L, S (not AST execution).
    n=17; Q=sum(counts.values());X=Q-1;L=p['edge_looks'];S=X-n
    observed=defaultdict(int)
    for hist in p['histogram']:observed[hist['row']]+=hist['count']
    observed['compare']=observed.pop('compare.same-width')+observed.pop('compare.different-width')
    pred={'top.entry':1,'length.tuple':1,'compare':2+(n+1)+Q+L,
          'sub.natural':n,'add.natural':X,'tuple.form':X,'case.form':X,
          'get.inside':4*L+S+3*X,
          'call.ordinary':1+n+2*Q+2*X+2*L,
          'literal.read':7+2*n+5*X+3*L+S,
          'local.read':7+5*n+10*L+12*X+S+9*Q}
    assert observed==pred,(colour,dict(observed),pred)
    assert p['structural_let_extensions']==2+n+Q+X
    assert p['structural_analyses']==n+3+2*Q+2*X+2*L
    assert sum(pred.values())==p['paid_steps']
    assert p['W']==sum(r['W']*r['count'] for r in p['histogram'])
    assert p['C']==sum(r['C']*r['count'] for r in p['histogram'])
    print(colour,'independent counts',counts,'first triangle',first_triangle,'direct quartets',quartets,'row-count controls PASS')
for u,v in itertools.product(range(17),repeat=2):
    assert Gs['red'][u][v]+Gs['blue'][u][v]==int(u!=v)
    assert Gs['red'][u][v]==Gs['blue'][3*u%17][3*v%17]
print('Complement and x->3x symmetry controls: 289 ordered pairs PASS; neither direct quartet check reduced by symmetry.')
