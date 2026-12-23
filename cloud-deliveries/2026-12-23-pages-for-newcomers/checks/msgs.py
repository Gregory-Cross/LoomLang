# runs one slip for every row of MESSAGES.md and prints what the script says
import json,subprocess,sys,copy
R="/home/visitor/w/LoomLang/"; T=open(R+"docs/start/first.json").read(); D=json.loads(T); TM=json.load(open(R+"docs/start/times.json"))
def run(text,obs="ordinary"):
    open("/tmp/m.json","w").write(text if isinstance(text,str) else json.dumps(text))
    p=subprocess.run(["python3",R+"reference/ocaml/linux-quickstart.py","/home/visitor/w/loom-linux","run","/tmp/m.json",obs],capture_output=True,text=True)
    return (p.stderr or p.stdout).splitlines()[0], p.returncode
def rep(a,b): assert T.count(a)>=1,a; return T.replace(a,b,1)
def ed(f,base=D):
    d=copy.deepcopy(base); f(d); return d
S=lambda d:d["program"]["definitions"]["main"]["sites"]; M=lambda d:d["program"]["definitions"]["main"]
def cs(d,name,els,branches,decl=None):
    M(d)["root"]="c"; S(d).clear(); S(d).update({"c":["case_of","s",name,branches,els],"s":["local","main.x"],"b":["literal","two"]})
    if decl is not None: d["declarations"]=decl
C=[("comma missing",rep('"five": 5,','"five": 5')),("decimal",rep('"five": 5,','"five": 5.5,')),("comma too many",rep('"C": 5}','"C": 5,}')),("single quotes name",rep('"five": 5',"'five': 5")),
("minus",rep('"five": 5,','"five": -5,')),("true",rep('"five": 5,','"five": true,')),("comment",'// x\n'+T),("single quote value",rep('"batch": "mine"','"batch": \'mine\'')),("leading zero",rep('"five": 5,','"five": 05,')),("repeat",rep('"two": 2','"five": 2')),
("grnat",rep('"grant"','"grnat"')),("nogrant",ed(lambda d:d.pop("grant"))),("profile",rep("a3b-pair","a3b")),("grant str",rep('"W": 40','"W": "40"')),("literal number",rep('["literal", "two"]','["literal", 2]')),("prim flat",rep('["left", "right"]]','"left", "right"]')),
("pool text",rep('"five": 5,','"five": ["text","a"],')),("pool string",rep('"five": 5,','"five": "a",')),("twin",rep('"two": 2','"two": 5')),("input unknown",rep('"input": "five"','"input": "six"')),("literal unknown",rep('"literal", "two"','"literal", "tow"')),
("site unknown",rep('["left", "right"]','["lft", "right"]')),("def unknown",ed(lambda d:d["program"]["definitions"]["main"]["sites"].update(product=["call","tims",["a","b"]]),TM)),("entry unknown",rep('"entry": "main"','"entry": "mian"')),
("unbound",rep('main.x','x')),("argcount",ed(lambda d:S(d).update(product=["call","times",["a"]]) or S(d).pop("b"),TM)),("form",rep('["prim", "add", ["left", "right"]]','["add", "left", "right"]')),
("nobuiltin",ed(lambda d:d.pop("builtin_pool"))),("pattern form",ed(lambda d:(M(d).update(root="k"),S(d).clear(),S(d).update(k=["call","f",["inp"]],inp=["local","main.x"]),d["program"]["definitions"].update(f={"parameters":["p"],"rules":[{"patterns":[["any","v"]],"body":"g"}],"sites":{"g":["literal","two"]}})))),("pattern choice",ed(lambda d:(M(d).update(root="k"),S(d).clear(),S(d).update(k=["call","f",["inp"]],inp=["local","main.x"]),d["program"]["definitions"].update(f={"parameters":["p"],"rules":[{"patterns":[["con","colour",0,[]]],"body":"g"}],"sites":{"g":["literal","two"]}})))),("mul",rep('"prim", "add"','"prim", "mul"')),("two parents",ed(lambda d:S(d).update(sum=["tuple",["left","left","right"]]))),("unreachable",ed(lambda d:S(d).update(spare=["literal","two"]))),("no root",ed(lambda d:M(d).pop("root"))),("both",ed(lambda d:M(d).update(rules=[]))),
("two handles faults",ed(lambda d:(d.update(offered=["x"]),d["grant"].pop("C")))),("twin tuples",ed(lambda d:d["pool"].update(t1=["tuple",["two"]],t2=["tuple",["two"]]))),("misspelt choice, used twice",ed(lambda d:(M(d).update(root="c"),S(d).clear(),S(d).update({"c":["tuple",["k","l"]],"k":["case","colour",0,"b"],"l":["case","colour",1,"e"],"b":["literal","two"],"e":["local","main.x"]})))),("2 faults",ed(lambda d:cs(d,"colour",None,[[0,"b"]]))),
("handle",rep('"offered": ["input"]','"offered": ["x"]')),("no C",rep(', "C": 5','')),("a3a case_of",ed(lambda d:(cs(d,"option","e",[[0,"b"]]),S(d).update(e=["literal","two"]),d["context"]["descriptors"].update(profile="a3a-pair")))),
("undeclared",ed(lambda d:(cs(d,"colour","e",[[0,"b"]]),S(d).update(e=["literal","two"])))),("choice count",ed(lambda d:(d["pool"].update(empty=["tuple",[]],col=["case","colour",2,0,"empty"]),d["admissions"].update(input="col"),d.update(declarations=[["colour",3]])))),
("coverage",ed(lambda d:cs(d,"option",None,[[0,"b"]]))),
("sel ordinary",rep('["main", "sum", 1]','["main", "nix", 1]')),("wrong kind",ed(lambda d:(d["admissions"].update(input="none"),d["pool"].update(empty=["tuple",[]],none=["case","option",2,0,"empty"])))),("stop",rep('"W": 40','"W": 35')),
("case_of operand",ed(lambda d:(S(d).update(left=["case_of","s","option",[[0,"b"]],"e"],s=["local","main.x"],b=["literal","two"],e=["literal","two"])))),
("case_of let operand",ed(lambda d:(S(d).update(left=["let","l0","k"],l0=["literal","two"],k=["case_of","s","option",[[0,"b"]],"e"],s=["local","main.x"],b=["literal","two"],e=["literal","two"])))),
("case_of field",ed(lambda d:(S(d).update(sum=["tuple",["left","right"]],left=["case_of","s","option",[[0,"b"]],"e"],s=["local","main.x"],b=["literal","two"],e=["literal","two"])))),
("name clash",ed(lambda d:(S(d).update(x=["local","main.x"],sum=["prim","add",["x","right"]]),S(d).pop("left")))),("profile no prim",ed(lambda d:(M(d).update(root="left"),S(d).pop("sum"),S(d).pop("right"),d["context"]["descriptors"].update(profile="a3b")))),("interrupted",rep('"no-external-interruption"','{"selection":["main","sum",1],"after":"hold","cause":"x"}')),("get operand",ed(lambda d:S(d).update(sum=["get","left","right"],left=["case_of","s","option",[[0,"b"]],"e"],s=["local","main.x"],b=["literal","two"],e=["literal","two"]))),("K1",rep('"K0"','"K1"')),("offered/two uses prim",ed(lambda d:S(d).update(sum=["prim","add",["left","left"]]) or S(d).pop("right"))),
("no rule",ed(lambda d:(M(d).update(root="k"),S(d).clear(),S(d).update(k=["call","f",["inp"]],inp=["local","main.x"]),d["program"]["definitions"].update(f={"parameters":["p"],"rules":[{"patterns":[["con","option",1,[["var","v"]]]],"body":"g"}],"sites":{"g":["local","f.r0.v"]}})))),
]
seen=[]
for n,t in C: m,r=run(t); seen.append(m); print(f"{n:22} {r} {m[:230]}")
for n,s in(("sel unknown",["main","nix",1]),("sel zero",["main","sum",0]),("sel let",["main","look",1])):
    d=copy.deepcopy(D)
    if n=="sel let": M(d)["root"]="look"; S(d)["look"]=["let","q","sum"]; S(d)["q"]=["literal","two"]
    d["selection"]=s; m,r=run(d,"linked-exact"); seen.append(m); print(f"{n:22} {r} {m[:230]}")

# every message quoted in a table of MESSAGES.md must have been seen (names of sites and values may differ)
import re
page=open(R+"docs/start/MESSAGES.md").read(); rows=[c for l in page.splitlines() if l.startswith("| `") for c in re.findall(r"`([^`]+)`",l.split(" | ")[0])]; miss=[]
for q in rows:
    pat=".*".join(re.escape(x) for x in q.split("…")); pat=re.sub(r"\\ (five|grnat|grant|x|2)(?=\\ |$)",r"\\ \\S+",pat)
    if not any(re.search(pat,m) for m in seen): miss.append(q)
print(len(rows),"quoted messages; not seen:",miss)
