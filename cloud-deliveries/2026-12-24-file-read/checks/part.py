"""part.py FOLDER: documents that the page forbids. Do the rules of Written.lean give them a meaning all the same? See 02-written.md."""
import json,sys,os,copy
D=lambda **k: k
base={"batch":"b","start":"s","context":{"admission":"a","admission_map":"m","build":"b","descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},"export":"b","program":"p",
 "schedule":"no-external-interruption","scope":"serial-root"},"pool":{"six":6,"two":2},"admissions":{"h":"six"},"offered":["h"],"grant":{"W":100,"C":100},"declarations":[],
 "program":{"entry":"main","definitions":{"main":{"parameters":["x"],"root":"r","sites":{"r":["prim","sub",["l","t"]],"l":["local","main.x"],"t":["literal","two"]}}}},
 "selection":["main","entry",1],"builtin_pool":[]}
def make():
    out={'00-right':base}
    def d(n,f): b=copy.deepcopy(base); f(b); out[n]=b
    m=lambda b: b['program']['definitions']['main']
    def digits(b): b['pool']['six']=["natural",7,"011"]
    d('01-width-that-isnt',digits)
    def twice(b): b["pool"]["also"]=["natural",3,"011"]
    d('02-one-content-twice',twice)
    def arity(b): m(b)['sites'].update(r=["call","f",["l","t"]]); b['program']['definitions']['f']={"parameters":["y"],"root":"a","sites":{"a":["local","f.y"]}}
    d('03-two-arguments-for-one-parameter',arity)
    def loose(b): m(b)['sites']['z']=["local","nothing"]
    d('04-site-on-no-path',loose)
    def guard(b): b['guard_mode']='x'; m(b)['conditions']=[{"test":"main","on":[0]}]
    d('05-guards',guard)
    def both(b): m(b)['rules']=[{"patterns":[["var","y"]],"body":"l"}]
    d('06-root-and-rules',both)
    def prof(b): b['context']['descriptors']['profile']='b2-pair'
    d('07-another-profile',prof)
    def shared(b): m(b)['sites'].update(r=["tuple",["l","l","t"]])
    d('08-site-at-two-places',shared)
    def two(b): m(b)['parameters']=["x","entry"]
    d('09-entry-with-two-parameters',two)
    def few(b):
        for k in ('batch','start','selection','builtin_pool'): del b[k]
        b['context']={k:b['context'][k] for k in ('descriptors','schedule')}; b['context']['descriptors']={"profile":"a4-pair"}
    d('10-members-missing',few)
    def ring(b): b['pool']['ring']=["tuple",["ring"]]
    d('11-ring-that-nobody-uses',ring)
    def a3a(b):
        b['context']['descriptors']['profile']='a3a-pair'; m(b)['sites'].update(r=["case_of","l","truth",[[0,"t"],[5,"u"]],None],u=["literal","two"])
    d('12-grounds-only',a3a)
    def dot(b): b['program']['definitions']={"a.b":{**m(b),"sites":{**m(b)['sites'],"l":["local","a.b.x"]}}}; b['program']['entry']='a.b'; b['declarations']=[["x.y",2]]
    d('13-names-with-a-dot',dot)
    return out
if __name__=='__main__':
    for n,b in make().items(): open(os.path.join(sys.argv[1],n+'.json'),'wb').write(json.dumps(b,ensure_ascii=False,separators=(',',':')).encode())
