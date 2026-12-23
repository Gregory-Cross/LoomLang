import json,copy
base=json.load(open("cases.json"))[0]["input"]
def raw(d,**kw):return json.dumps(d,ensure_ascii=False,**kw)
def clone(change):
    d=copy.deepcopy(base);change(d);return d
def pair(name,L,R,same):return dict(name=name,left=raw(L),right=raw(R),same=same)
checks=[]
checks.append(pair("natural-value",base,clone(lambda d:d["pool"].update(n=3)),False))
checks.append(pair("numeric-vs-bit-tag",base,clone(lambda d:d["pool"].update(n=["natural",2,"01"])),False))
checks.append(pair("map-written-order",base,dict(reversed(list(base.items()))),False))
checks.append(pair("grant-member-order",base,clone(lambda d:d.update(grant={"C":0,"W":0})),False))
checks.append(pair("declaration-order",clone(lambda d:d.update(choices=[["A",1],["B",2]])),clone(lambda d:d.update(choices=[["B",2],["A",1]])),False))
checks.append(pair("repeat-vs-other-path",clone(lambda d:d.update(pool={"n":2,"m":3,"t":["tuple",["n","n"]]},admission_map={"h":"t"})),clone(lambda d:d.update(pool={"n":2,"m":3,"t":["tuple",["n","m"]]},admission_map={"h":"t"})),False))
checks.append(pair("ordered-pool-slots",clone(lambda d:d.update(pool={"n":2,"m":3,"t":["tuple",["n","m"]]},admission_map={"h":"t"})),clone(lambda d:d.update(pool={"n":2,"m":3,"t":["tuple",["m","n"]]},admission_map={"h":"t"})),False))
checks.append(dict(name="input-whitespace",left=raw(base,separators=(",",":")),right=raw(base,indent=2)+"\n",same=True))
u=clone(lambda d:d.update(choices=[["é",1]]))
checks.append(dict(name="escape-spelling",left=raw(u),right=json.dumps(u,ensure_ascii=True),same=True))
checks.append(pair("unicode-not-normalized",u,clone(lambda d:d.update(choices=[["e\u0301",1]])),False))
checks.append(pair("prim-positions",clone(lambda d:d["definitions"]["main"].update(sites={"a":["prim","add",["b","b"]],"b":["literal","n"]})),clone(lambda d:d["definitions"]["main"].update(sites={"a":["prim","add",["b","c"]],"b":["literal","n"],"c":["literal","n"]})),False))
rejections=[dict(name="duplicate-outer",raw=raw(base)[:-1]+',"profile":"a3b-pair"}',status="DOCUMENT-ERROR"),dict(name="duplicate-nested",raw=raw(base).replace('"n": 2','"n": 2, "n": 2'),status="DOCUMENT-ERROR"),dict(name="bad-grant",raw=raw(clone(lambda d:d.update(grant={"C":0}))),status="PRE-ENTRY-ONE"),dict(name="unsupported-envelope",raw='{"context":{}}',status="UNSUPPORTED")]
exact=[dict(name="ordered-array-repetition",raw=checks[5]["left"],path=["pool","t"],tree=["array",[["string","tuple"],["array",[["string","n"],["string","n"]]]]]),dict(name="natural-versus-string",raw=raw(base),path=["pool","n"],tree=["natural",2]),dict(name="selected-site-order",raw=raw(base),path=["selection"],tree=["array",[["string","main"],["string","a"],["natural",1]]]),dict(name="grant-map-order",raw=raw(base),path=["grant"],tree=["object",[["W",["natural",0]],["C",["natural",0]]]])]
json.dump(dict(pairs=checks,rejections=rejections,exact=exact),open("v2_cases.json","w"),ensure_ascii=False,indent=2)
