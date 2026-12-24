import json,os,pathlib,re,subprocess,sys,tempfile
S=pathlib.Path(os.environ["S"]); tree=sys.argv[1]; sys.dont_write_bytecode=True; sys.path.insert(0,str(S/tree/"compiler/m2/machine")); import a1_bundle
r={}
for k,i in (("four",0),("e3",3)):
    raw=pathlib.Path(open(S/"starts"/(k+".tsv")).readlines()[i].split("\t")[1].strip()).read_bytes(); u,_=a1_bundle.bundle(raw,"production",None,0)
    with tempfile.TemporaryDirectory() as d:
        for n,b in u.items(): pathlib.Path(d,n).write_bytes(b)
        for n in ("m1_records","m1_runtime","program"): subprocess.run(["x86_64-w64-mingw32-gcc","-std=c11","-O0","-fno-inline","-fstack-usage","-c",n+".c","-o",n+".o"],cwd=d,check=True); r.update({k+" "+m[0]:int(m[1]) for m in re.findall(r"(?m):(\w+)\t(\d+)\t",pathlib.Path(d,n+".su").read_text())})
json.dump(r,open(S/("t/frames-%s.json"%tree),"w"))
