from pathlib import Path
from difflib import unified_diff
import sys
p=Path(sys.argv[1]); d=Path(sys.argv[2])
s=p.read_text()
def patch(name,changes):
 global s
 old=s
 for a,b in changes:
  assert s.count(a)==1,(name,s.count(a),a)
  s=s.replace(a,b)
 (d/(name+'.patch')).write_text(''.join(unified_diff(old.splitlines(True),s.splitlines(True),fromfile='a/certify.py',tofile='b/certify.py')))
patch('01-cli', [('''    with open(sys.argv[1], "rb") as a, open(sys.argv[2], "rb") as b:
        try:
            document = json.loads(a.read(), object_pairs_hook=once)
        except (Refused, ValueError) as fault:
            sys.exit(f"REFUSED, the start: {fault}")
        subject = sys.argv[3] if len(sys.argv) == 4 else None
    accepted, why = check(document, b.read(), subject)''','''    try:
        need(len(sys.argv) in (3,4), "usage: certify.py START C [SUBJECT]")
        with open(sys.argv[1], "rb") as a, open(sys.argv[2], "rb") as b:
            document = json.loads(a.read(), object_pairs_hook=once)
            source = b.read()
    except (Refused, ValueError, OSError) as fault:
        print("REFUSED, input:", fault)
        sys.exit(1)
    subject = sys.argv[3] if len(sys.argv) == 4 else None
    accepted, why = check(document, source, subject)''')])
patch('02-analysis', [('''        self.definitions, self.entry = program["definitions"], program["entry"]''','''        self.definitions, self.entry = program["definitions"], program["entry"]
        self.reserved_first = {self.entry.encode()} | {string(row[9]) for row in self.nodes if row[3] == "CALL"}'''),('''            listed = [j for j, _ in item[3]]''','''            need(self.profile == "a3b-pair", "analysis in this profile")
            listed = [j for j, _ in item[3]]'''),('''        profile = start["context"]["descriptors"]["profile"]''','''        self.profile = profile = start["context"]["descriptors"]["profile"]'''),('''                self.variable["var", i, k, 0] = number(c)''','''                need(number(c) != 0 or name.encode() not in self.reserved_first, "analysis cell zero reserved")
                self.variable["var", i, k, 0] = number(c)''')])
patch('03-rules', [('''        for k, (rule, (child, site)) in enumerate(zip(rules, pairs)):
            need(len(rule["patterns"]) == n, "arity of a head")
            scope = {}''','''        always = False
        for k, (rule, (child, site)) in enumerate(zip(rules, pairs)):
            need(len(rule["patterns"]) == n, "arity of a head")
            scope = {}
            free, unrestricted = n, True'''),('''                if variable is not None:
                    scope[full] = [("var", i, k, j)]''','''                unrestricted &= not asked
                if variable is not None:
                    need(number(c) >= free, "rule variable cells not increasing from arity")
                    free = number(c) + 1
                    scope[full] = [("var", i, k, j)]'''),('''                    self.variable["var", i, k, j] = number(c)
            self.visit''','''                    self.variable["var", i, k, j] = number(c)
                else:
                    need(len(asked)>0 and number(c)==0, "unnamed pattern has no tag or nonzero cell")
            always |= unrestricted
            self.visit'''),('''        need(used == len(tags) - 1''','''        need(always, "no unrestricted rule head")
        need(used == len(tags) - 1''')])
# correct indentation of variable assignment (first replacement inserted else ahead of original)
# rewrite patch 03 if necessary via separate correction before saving; inspect below
patch('04-prologue', [('''        need(not declared or steps[0] == ("declare_b",), "int b outside prologue")''','''        need(not declared or steps[0] == ("declare_b",) or (not top and steps[:2]==[("nothing",),("declare_b",)]), "int b outside prologue")'''),('''                need(not steps and ends == {"stop:"}, "int b outside function prologue")''','''                need((not steps or (not top and steps == [("nothing",)])) and ends == {"stop:"}, "int b outside function prologue")''')])
patch('05-grammar', [('''                self.array[name] = rows(m[4]) if m[4][0] == "{" else atoms(m[4])''','''                if isinstance(name, tuple) and name[0] == "heads":
                    need(("tags",name[1]) in self.array,"heads before tags")
                self.array[name] = rows(m[4]) if m[4][0] == "{" else atoms(m[4])'''),('''                need(m, "array reference")''','''                need(m and str(int(m[2]))==m[2], "array reference or aliased suffix")'''),('''        self.loops = steps[:1] == [("body",)]''','''        self.jumped = False
        self.loops = steps[:1] == [("body",)]'''),('''        need(not steps, "steps after the end")''','''        need(not steps, "steps after the end")
        need(not self.loops or self.jumped, "unused body label")'''),('''            self.take(steps, "jump", i)''','''            self.take(steps, "jump", i)
            self.jumped = True''')])
patch('06-count-root', [('''        tops = {}
        for i, row in enumerate(self.nodes[1:], 1):
            if row[6] == "0":''','''        need(2 <= len(self.nodes) <= 8000001, "image row count")
        tops = {}
        for i, row in enumerate(self.nodes[1:], 1):
            if row[6] == "0":
                need(i+1==len(self.nodes) or string(row[8])!=string(self.nodes[i+1][8]), "root not last row of definition")''')])
(d/'certify.py').write_text(s)
