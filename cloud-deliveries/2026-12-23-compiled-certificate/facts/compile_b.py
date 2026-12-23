from compile import *
u = units()
SUM = docs.contributor()[1]; s = units(SUM)
swap = lambda f, *k: [k[1] if x == k[0] else k[0] if x == k[1] else x for x in f]
print("-- strings: a site named n??/, by the writer and by hand")
named = json.loads(LEAF); named["program"]["definitions"]["d"] = dict(parameters=["p"], root="n??/x", sites={"n??/x": ["local", "d.p"]}); named["selection"] = ["d", "n??/x", 1]
named = rig.raw(named); w = units(named)
print([l for l in w["program.c"].decode().splitlines() if "LOCAL" in l])
trial("writer's octal, -std=c11", w, run=[named])
raw = edit(w, "program.c", r"n\077\077\057x", "n??/x", 2)
loose = [f for f in FLAGS if f != "-Werror"]
gnu = lambda fl: [f.replace("c11", "gnu11") for f in fl]
trial("??/ in the text, -std=c11 -Wall -Werror", raw, run=[named])
trial("??/ in the text, -std=c11, no -Werror", raw, flags=loose, run=[named])
trial("??/ in the text, -std=gnu11 -Wall -Werror", raw, flags=gnu(FLAGS), run=[named])
trial("??/ in the text, -std=gnu11, no -Werror", raw, flags=gnu(loose), run=[named])
trial("??/ in the text, -std=c11, no warnings asked (-w)", raw, flags=[f for f in loose if not f.startswith("-W")] + ["-w"], run=[named])
print("-- initializers")
row = '{"n0","d.n0",NULL,LOCAL,0,0,0,0,"d",NULL,0,0,1,NULL,NULL,0,0,0,NULL,NULL},'
for name, new in (("one value too many in a row", row[:-2] + ",0},"), ("one value too few in a row", row.replace(",NULL,NULL},", ",NULL},"))):
    x = edit(u, "program.c", row, new)
    trial(name, x); trial(name + ", no -Werror", x, flags=loose, run=[LEAF])
print("-- order of struct members and of enum values in a1.h, all units the same")
ORDER = "    size_t left,right,parent,position;\n"
trial("sum, as it is", s, run=[SUM])
trial("a1.h: occ and site exchanged", edit(s, "a1.h", "const char *occ,*site,*literal;", "const char *site,*occ,*literal;"), run=[SUM])
trial("a1.h: parent and position exchanged", edit(s, "a1.h", "left,right,parent,position;", "left,right,position,parent;", 2 if s["a1.h"].count(b"left,right,parent,position;") == 2 else 1), run=[SUM])
trial("a1.h: definition and binder of the image exchanged", edit(s, "a1.h", "*profile,*definition,*binder;", "*profile,*binder,*definition;"), run=[SUM])
trial("a1.h: ADD and SUB exchanged in the enum", edit(s, "a1.h", "CALL,LET,ADD,SUB,COMPARE", "CALL,LET,SUB,ADD,COMPARE"), run=[SUM])
trial("a1.h: GET and LENGTH exchanged in the enum", edit(s, "a1.h", "TUPLE,GET,LENGTH,CASE", "TUPLE,LENGTH,GET,CASE"), run=[SUM, docs.contributor()[4]][:1])
print("-- the image's fields, wrong in the text")
sub = json.loads(rig.a1_emit.prepare(LEAF, "ordinary")[1])["subject"]
trial("another subject digest", edit(u, "program.c", sub, sub[::-1]), run=[LEAF])
trial("another profile", edit(u, "program.c", r"\141\063\141\055", r"\141\063\142\055"), run=[LEAF])
trial("edition 2", edit(u, "program.c", "written,0,0,3,declared", "written,0,0,2,declared"), run=[LEAF])
trial("the binder's name d.q", edit(u, "program.c", '"d.p",nodes', '"d.q",nodes'), run=[LEAF])
trial("the site's name d.n1", edit(u, "program.c", '{"n0","d.n0"', '{"n0","d.n1"'), run=[LEAF])
trial("count of choices 3, order has 4 alternatives", edit(u, "program.c", '{"order","3"}', '{"order","4"}'), run=[LEAF])
trial("the projection is left out of a normal end", edit(u, "program.c", "if(!a1_project(r)) { if(r->transport_stop || r->resource) goto stop; return M1_INVALID; }\n", ""), run=[LEAF])
print("-- names at the linker")
extra = lambda text: {**u, "program.c": u["program.c"] + text}
trial("text defines a1_at_least too", extra(b"bool a1_at_least(const char *s,size_t v) { (void)s; return v!=0; }\n"))
trial("text defines nat_compare too", extra(b"int nat_compare(const m1_nat *x,const m1_nat *y) { return x==y; }\n"))
trial("text defines a static by the runtime's inner name `owner`", extra(b"static __attribute__((unused)) int owner(void) { return 1; }\n"), run=[LEAF])
trial("text defines the C library's memcpy-like name `strcmp`", extra(b"int strcmp(const char *a,const char *b) { while (*a && *a==*b) { ++a; ++b; } return (unsigned char)*a-(unsigned char)*b; }\n"), run=[LEAF])
trial("text calls a helper that nobody declares", edit(u, "program.c", "a1_abandon(r,&f);", "a1_abandom(r,&f);"))
