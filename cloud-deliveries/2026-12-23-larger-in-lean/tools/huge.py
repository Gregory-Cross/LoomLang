import json,sys,subprocess,time
sys.path.insert(0,'e/checks'); import compare as C
base=json.loads(open('one.jsonl').read())
def d(op,x,y,W,c): 
    b=json.loads(json.dumps(base)); b['pool']={'x':x,'u':y}; b['grant']={'W':W,'C':c}; b['start']=f'{op}'
    b['program']['definitions']['halves']['sites']={"half":["prim",op,["n","one"]],"n":["local","halves.in0"],"one":["literal","u"]}; b['program']['definitions']['halves']['root']='half'
    return json.dumps(b)
for t,a in {"0 shl 2^70, paid":('shl',0,2**70,10**30,9),"1 shr 2^70":('shr',1,2**70,10**3,9),"1 shl 2^40, construction short":('shl',1,2**40,10**30,9),"1 shl 2^70, construction short":('shl',1,2**70,10**30,9),"1 shl 7999000 construction short":('shl',1,7999000,10**30,9)}.items():
    l=d(*a); open('h.jsonl','w').write(l+'\n')
    for who,f in (("evaluator",lambda:C.ask('evimg/evaluator',l)),("e3run",lambda:json.loads(subprocess.run([sys.argv[1],'h.jsonl'],capture_output=True,timeout=20,check=True).stdout))):
        s=time.time()
        try: r=json.dumps(f()['ordinary']['run']['end'])[:260]
        except Exception as e: r=repr(e)[:300]
        print(t,'|',who,'|',r,'| %.1fs'%(time.time()-s))
