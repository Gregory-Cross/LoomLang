"""Question 2 on 0619: its first program x+2 (its own start, its own reader of the text), the emitter's text changed after printing."""
from image import *
import re
D = Path(sys.argv[3])
s = json.loads((D / "measurement/starts/x-plus-2-large.json").read_bytes())
t = text(s)
# lines 13 to 25 and 66 to 73 of 0619's measurement/compare-r1.py, as they stand there
source = (D / "measurement/compare-r1.py").read_text()
expected_cleanup = eval(source[source.index("expected_cleanup=") + 17:source.index("def cap")])
def reads(s_):
    body = s["program"]["definitions"]["d"]["sites"]
    sequence=[int(x) for x in re.findall(r'^if\(!a1_step\(r,&f,(\d+)\)\) goto stop;',s_,re.M)]
    match_nodes=re.findall(r'^\{"(entry|a|b|r)","d\.(?:entry|a|b|r)",(NULL|"k"),(ENTRY|LOCAL|LITERAL|ADD),',s_,re.M)
    expect_nodes=[('entry','NULL','ENTRY'),('a','"k"' if body['a'][0]=='literal' else 'NULL',body['a'][0].upper()),('b','"k"' if body['b'][0]=='literal' else 'NULL',body['b'][0].upper()),('r','NULL','ADD')]
    if 'if(!a1_release(r,&f,2,false)) return M1_INVALID;' not in s_: return False
    at=s_.index('if(!a1_release(r,&f,2,false)) return M1_INVALID;')
    expect='\n'.join(expected_cleanup)+'\n}'
    return sequence==[0,1,2,3] and match_nodes==expect_nodes and 'cell frame[4]={0};' in s_ and 'static const size_t args_3[]={1,2};' in s_ and s_[at:at+len(expect)]==expect
line = lambda i: f"if(!a1_step(r,&f,{i})) goto stop;\n"
row = lambda occ: next(l for l in t.split("\n") if l.startswith('{"%s"' % occ))
changes = {
 "nothing": [],
 "A the two reads exchanged": [(line(1) + line(2), line(2) + line(1))],
 "B row r says SUB, not ADD": [(row("r"), row("r").replace("ADD", "SUB"))],
 "C cell 1 handed out, not cell 3": [("if(!a1_move(r,&f,3)) goto stop;", "if(!a1_move(r,&f,1)) goto stop;")],
 "D row a carries the site of b": [(row("a"), row("a").replace('"d.a"', '"d.b"'))],
 "E one more line at the top, a macro": [('#include "a1.h"\n', '#include "a1.h"\n#define a1_move(r,f,i) (a1_release(r,f,3,true) && a1_step(r,f,1) && (a1_move)(r,f,1))\n')],
}
right = evaluator(s)["ordinary"]
print(row("a"), row("b"), row("r"), sep="\n")
for name, edits in changes.items():
    new = t
    for old, by in edits: assert new.count(old) == 1; new = new.replace(old, by)
    code, out, why = image(s, edits, name)["ordinary"]
    lines = [json.loads(l) for l in out.splitlines()]
    seen = [l.get("site", "") + " " + l.get("event", "") for l in lines[:-1]], lines[-1].get("projection", {}).get("result", "breaks off") if lines else None
    print(f"{name}\n   exit {code}, {'the same record' if (code, out) == right[:2] else 'ANOTHER RECORD'}: {seen} {why.strip()[:90]}")
    print("   0619's own script on the text:", "passes" if reads(new) else "notices")
