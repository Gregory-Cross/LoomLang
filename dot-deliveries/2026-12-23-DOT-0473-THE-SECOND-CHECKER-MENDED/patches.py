import pathlib,difflib
Q=pathlib.Path(__file__).resolve().parent.parent;D=Q/'delivery';source=next((Q/'inputs/cloud-deliveries').glob('*compiled-certificate'))/'certify/certify.py'
s=source.read_text()
def patch(name,edits):
 global s
 a=s
 for old,new in edits:
  assert s.count(old)==1,(name,old,s.count(old));s=s.replace(old,new,1)
 (D/(name+'.patch')).write_text(''.join(difflib.unified_diff(a.splitlines(True),s.splitlines(True),fromfile='a/certify.py',tofile='b/certify.py')))
patch('a-jump', [('''            self.sets.pop()
            return False
''','''            # Runtime copies argument to formal j then clears the source.
            # Old formal cells must be empty, including all argument sources.
            need(not set(self.cells) & set(self.formals), "jump destination is held")
            self.sets.pop()
            return False
''')])
patch('b-postorder',[('''        need(all(0 < c < i for c in self.children[i]), "a child after its parent")
''','''        need(all(0 < c < i for c in self.children[i]), "a child after its parent")
        need(not self.children[i] or self.children[i][-1] == i-1, "last child is not the preceding row")
''')])
patch('c-declarations',[
('''        given = set()
''','''        given, prototypes = set(), set()
'''),
('''                self.size[m[2]] = int(m[3])
''','''                need(int(m[3]) > 0, "zero-size declared table")
                self.size[m[2]] = int(m[3])
'''),
('''            elif re.fullmatch(rf"static bool definition_{NUMBER}\\(run \\*,activation \\*,size_t,cell \\*\\);", line):
                pass
''','''            elif m := re.fullmatch(rf"static bool definition_{NUMBER}\\(run \\*,activation \\*,size_t,cell \\*\\);", line):
                n = int(m[1])
                need(n not in prototypes, "duplicate prototype")
                prototypes.add(n)
'''),
('''                while (inside := self.next()) not in NAMING[line]:
                    need(inside in PLAIN and "a1_cell" in line or any(re.fullmatch(w, inside) for w in WORDS) and all(re.fullmatch(STRING, s) for s in re.findall(r'"[^"]*"', inside)),
                         "naming " + inside[:60])
''','''                self.naming(line)
'''),
('''        need(len(given) == 4 + len(NAMING) and self.image and self.nodes and "root" in self.bodies, "a part is missing")
''','''        need(len(given) == 4 + len(NAMING) and self.image and self.nodes and "root" in self.bodies, "a part is missing")
        need(prototypes == set(self.bodies)-{"root"}, "prototype/body correspondence")
        # Every array must be referenced by the image or a row; tags belong to heads.
        names = {"written", "declared", "choices", "spoiled"}
        for optional in ("first", "ruled"):
            if optional in self.image: names.add(optional)
        for r in self.nodes:
            for column in (13,14,18,19):
                if r[column] == "NULL": continue
                m = re.fullmatch(r"(args|formals|arms|heads)_([0-9]+)", r[column])
                need(m, "array reference")
                kind, n = m[1], int(m[2]); names.add((kind,n))
                if kind == "heads": names.add(("tags",n))
        need(set(self.array) == names, "unused or missing array")
        tables = {"loom_a1_tickets","loom_a1_visits"}
        tables.update(x for x in TABLES if x in self.image)
        need(set(self.size) == tables, "unused or missing backing table")

    def naming(self, head):
        switched = "a1_cell" in head
        isread = "bool read" in head
        word = WORDS[0 if isread else 1]
        if switched:
            need(self.next() == ("if(i==SIZE_MAX) return a1_empty(i,read);" if isread else "if(i==SIZE_MAX) return a1_full(i);"), "diagnostic projection")
            need(self.next() == "switch(call) {", "diagnostic switch")
        cases, indices = set(), set()
        in_group = False
        while (inside := self.next()) not in NAMING[head]:
            if switched and (m := re.fullmatch(rf"case {NUMBER}:", inside)):
                n = int(m[1])
                need(n not in cases and (not in_group or not indices), "diagnostic case order")
                cases.add(n); in_group = True
            elif switched and inside == "break;":
                need(in_group, "diagnostic break")
                in_group = False; indices = set()
            else:
                need((not switched or in_group) and re.fullmatch(word, inside), "diagnostic grammar")
                need(all(re.fullmatch(STRING, s) for s in re.findall(r'"[^"]*"', inside)), "diagnostic string")
                m = re.match(r"if\\(i==(\\d+)\\)", inside); n = int(m[1])
                need(n not in indices, "duplicate diagnostic index")
                indices.add(n)
        need(not in_group, "unterminated diagnostic case")
'''),
('''        steps = self.block(top, bad, {"stop:"})
''','''        steps = self.block(top, bad, {"stop:"})
        # A declaration in a nested block cannot establish the outer b.
        declared = [s for s in steps if s[0] == "declare_b"]
        def chooses(xs):
            return any(s[0] in ("select","match") for s in xs)
        need(len(declared) == int(chooses(steps)), "int b declaration/usage")
        need(not declared or steps[0] == ("declare_b",), "int b outside prologue")
'''),
('''            elif line in ("int b;", "(void)pass;"):
                need(all(s[0] == "nothing" for s in steps), "declaration")
                steps.append(("nothing",))
''','''            elif line == "int b;":
                need(not steps and ends == {"stop:"}, "int b outside function prologue")
                steps.append(("declare_b",))
            elif line == "(void)pass;":
                need(not top and not steps and ends == {"stop:"}, "pass declaration")
                steps.append(("nothing",))
'''),
('''        steps = [s for s in steps if s[0] != "nothing"]
''','''        steps = [s for s in steps if s[0] not in ("nothing","declare_b")]
''')])
patch('d-subject',[
('''    need(re.fullmatch(rb"[0-9a-f]{64}", digest) and subject in (None, digest.decode()), "subject")
''','''    need(isinstance(subject,str) and re.fullmatch(rb"[0-9a-f]{64}", digest) and subject == digest.decode(), "subject")
'''),
('''    sys.setrecursionlimit(20000)
    try:
''','''    if subject is None:
        return False, "UNBOUND: no independently supplied subject digest"
    sys.setrecursionlimit(20000)
    try:
'''),
('''    accepted, why = check(document, b.read())
    print("ACCEPTED, least sizes" if accepted else "REFUSED", why)
    sys.exit(not accepted)
''','''    subject = sys.argv[3] if len(sys.argv) == 4 else None
    accepted, why = check(document, b.read(), subject)
    print("CERTIFIED, capacity bound" if accepted else "UNBOUND" if subject is None else "REFUSED", why)
    sys.exit(0 if accepted else 2 if subject is None else 1)
''')])
# E: runtime count peak, not arbitrary extra slot. Correct missing transient reserve for nested unopened callee frame at depth-limit? derive after measured tests; no numeric change until evidence.
patch('e-capacity-comment',[
('''    # The most at one time, over at most DEPTH live frames. While a callee takes its arguments, the caller's set is open and its cells are empty.
''','''    # Entry commit gives root level 1; maximum 64 frames, 63 entered calls.
    # Runtime checks before each push/acquisition, so count the post-insertion
    # simultaneous occupancy (not occupancy plus an additional spare).
    # While a callee receives arguments the caller set is open and argument
    # cells empty. The blocked depth-64 call can still open and stage arguments.
''')])
(D/'certify.py').write_text(s)
