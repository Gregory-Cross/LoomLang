import sys, json, rc
rows=(rc.TREE/"compiler/m2/editions/E4/tests/starts.jsonl").read_bytes().split(b"\n")
raw=rows[int(sys.argv[1])]
for mode in ("production","development"):
    img,meta=rc.build(raw,mode)
    for o in ("ordinary","linked-exact"):
        r=rc.run(img,rc.offer(raw,o),log=True); e=rc.evaluator(raw,o)
        print(mode,o,r[0],e[0],r[1]==e[1],len(r[1]),r[2],rc.clean(r[3]),r[4][-1],meta["stack"])
        if r[1]!=e[1]: print(rc.first_difference(r[1],e[1]))
