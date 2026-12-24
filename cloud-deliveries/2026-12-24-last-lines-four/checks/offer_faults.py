import os,sys,json
S=sys.argv[1]; os.environ.update(LOOM_TREE=S+"/fin",LOOM_EVALUATOR=S+"/ev-fin/evaluator",LOOM_WORK=S+"/me/w-offer"); sys.path.insert(0,S+"/me/linux")
import both,a1_emit,subprocess
d=json.loads('{"batch":"B","start":"s","context":{"admission":"A","admission_map":"M","build":"B","descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},"export":"b","program":"P","schedule":"no-external-interruption","scope":"serial-root"},"pool":{"x":13,"y":3},"admissions":{"h":"x"},"offered":["h"],"builtin_pool":[],"grant":{"W":200,"C":20},"declarations":[],"program":{"entry":"d","definitions":{"d":{"parameters":["p"],"root":"n","sites":{"n":["prim","divmod",["a","b"]],"a":["local","d.p"],"b":["literal","y"]}}}},"selection":["d","n",1]}')
im=both.image(d,"production"); o=a1_emit.prepare(a1_emit.written(d),"ordinary")[1]
def go(n,b):
    rr,rw=os.pipe(); lr,lw=os.pipe(); p=subprocess.run([str(im)],input=b,capture_output=True,env={"LOOM_M1_READY":str(rw),"LOOM_M2_LIVE":str(lw),"LOOM_M2_CHALLENGE":"0"*32},pass_fds=(rw,lw)); [os.close(x) for x in (rr,rw,lr,lw)]; print(n,"|",p.returncode,len(p.stdout),p.stderr)
j=json.loads(o); print({k:(v if len(str(v))<70 else "...") for k,v in j.items()}); r=lambda a,b:o.replace(a,b,1)
go("right",o); go("another format",r(b"M2-offer",b"M9-offer")); go("another observer",r(b'"observer":"ordinary"',b'"observer":"tea"')); go("another subject",r(j["subject"].encode(),b"0"*64)); go("another profile",r(b"a4-pair",b"a3b-pair")); go("empty",b""); go("no LF",o[:-1]); go("cut",o[:-30]+b"\n"); go("BOM",b"\xef\xbb\xbf"+o); go("W text",r(b'"200"',b'"2x0"') if b'"200"' in o else o)
go("scope",r(b"serial-root",b"tea")); go("handle twice",o)
print("declarations")
for w in ([["t",2]],[["truth",2]],[["t",2],["t",2]]):
    e=json.loads(json.dumps(d)); e["declarations"]=w; q=a1_emit.prepare(a1_emit.written(e),"ordinary")[1]; print(w,"same subject:",json.loads(q)["subject"]==j["subject"]); go("offer with those declarations to the image without",q)
    print("evaluator",both.evaluated(e,"ordinary")[0]); im2=both.image(e,"production"); keep=im; im=im2; go("its own image",q); im=keep
