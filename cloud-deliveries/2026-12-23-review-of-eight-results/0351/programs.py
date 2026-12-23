"""Three programs written from SHEET.md alone; builds starts, runs both observers at price, price-1 work, price-1 construction."""
import json,subprocess,sys,copy
EV=sys.argv[1]
def start(name,profile,pool,defs,W,C,sel):
    p={"e":["tuple",[]],"none":["case","option",2,0,"e"]}; p.update(pool)
    return {"admissions":{"h0":"v0"},"batch":"E3","builtin_pool":["e","none"],
     "context":{"admission":"A0","admission_map":"MLocal","build":"B0","descriptors":{"canonical":"K0","hash":"H0","profile":profile},
      "export":"b","program":"PLocal","schedule":"no-external-interruption","scope":"serial-root"},
     "declarations":[["a",2]],"grant":{"C":C,"W":W},"offered":["h0"],"pool":p,
     "program":{"definitions":defs,"entry":"d"},"selection":sel,"start":name}
P={}
P["P1"]=start("P1","a3a-pair",{"v0":12,"five":5},{
 "d":{"parameters":["p"],"root":"l","sites":{"l":["let","i","c"],"i":["prim","add",["i1","i2"]],"i1":["local","d.p"],"i2":["literal","five"],
      "c":["call","g",["c1","c2"]],"c1":["local","d.l"],"c2":["local","d.p"]}},
 "g":{"parameters":["a","b"],"root":"s","sites":{"s":["prim","sub",["s1","s2"]],"s1":["local","g.a"],"s2":["local","g.b"]}}},96,8,["g","s",1])
P["P2"]=start("P2","a3b-pair",{"v0":9,"three":3,"one":1,"zero":0},{
 "d":{"parameters":["p"],"root":"l","sites":{"l":["let","t","s"],"t":["tuple",["t0","t1","t2"]],"t0":["local","d.p"],"t1":["literal","three"],"t2":["local","d.p"],
      "s":["case_of","k","option",[[1,"r"]],"z"],"k":["case","option",1,"g"],"g":["get","g1","g2"],"g1":["local","d.l"],"g2":["literal","one"],
      "r":["tuple",["r0","r1"]],"r0":["length","r2"],"r2":["local","d.l"],"r1":["local","d.s.b0"],"z":["literal","zero"]}}},39,11,["d","r",1])
P["P3"]=start("P3","a3b-pair",{"v0":["case","option",2,1,"s1"],"s1":["case","option",2,1,"none"],"zero":0,"one":1},{
 "d":{"parameters":["p"],"root":"c","sites":{"c":["call","f",["c1","c2"]],"c1":["local","d.p"],"c2":["literal","zero"]}},
 "f":{"parameters":["n","acc"],"rules":[
   {"patterns":[["con","option",0,[]],["var","acc"]],"body":"n0"},
   {"patterns":[["con","option",1,[["var","x"]]],["var","acc"]],"body":"n1"}],
  "sites":{"n0":["local","f.r0.acc"],"n1":["call","f",["n2","n3"]],"n2":["local","f.r1.x"],"n3":["prim","add",["n4","n5"]],
           "n4":["local","f.r1.acc"],"n5":["literal","one"]}}},61,3,["f","n0",1])
if __name__=="__main__":
    for n,s in P.items():
        for tag,dw,dc in (("",0,0),("-w",-1,0),("-c",0,-1)):
            t=copy.deepcopy(s); t["grant"]["W"]+=dw; t["grant"]["C"]+=dc; t["start"]=n+tag
            b=json.dumps(t,sort_keys=True,separators=(",",":")).encode()
            for ob in ("ordinary","linked-exact"):
                r=subprocess.run([EV,n+tag,ob,"program",b.hex()],capture_output=True,timeout=20)
                print("==",n+tag,ob,"exit",r.returncode); print((r.stdout+r.stderr).decode()[:1800])
