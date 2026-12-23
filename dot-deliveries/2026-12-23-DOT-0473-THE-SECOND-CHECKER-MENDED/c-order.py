import pathlib,difflib
d=pathlib.Path(__file__).resolve().parent;p=d/'certify.py';a=p.read_text();s=a
edits=[
('''                need(TABLES.get(m[2]) == m[1] and m[2] not in self.size, "table " + line)
''','''                need(TABLES.get(m[2]) == m[1] and m[2] not in self.size and self.image is None, "table " + line)
'''),
('''                name = (m[2], int(m[3])) if m[3] else m[2]
''','''                need(not self.nodes, "metadata declaration after node rows")
                name = (m[2], int(m[3])) if m[3] else m[2]
'''),
('''                need(line.endswith("};") and line.count("{NULL,NULL}") == 1, "image row")
''','''                need(self.nodes and "cell loom_a1_projection={0};" in given and line.endswith("};") and line.count("{NULL,NULL}") == 1, "image row")
'''),
('''            elif line in GIVEN and line not in given:
                given.add(line)
''','''            elif line in GIVEN and line not in given:
                if line.startswith("const image"): need(self.image is not None, "image accessor before image")
                if line.startswith("m1_status"): need("root" in self.bodies, "root wrapper before body")
                given.add(line)
'''),
('''                need(n not in prototypes, "duplicate prototype")
''','''                need(n not in prototypes and not self.bodies, "duplicate or late prototype")
'''),
('''                self.bodies["root"] = self.body(True)
''','''                need(self.image is not None and "fill" in given, "body before image or fill")
                self.bodies["root"] = self.body(True)
'''),
('''                self.bodies[int(m[1])] = self.body(False)
''','''                need(self.image is not None and "fill" in given and int(m[1]) in prototypes, "body before its declaration")
                self.bodies[int(m[1])] = self.body(False)
''')]
for old,new in edits:
 assert s.count(old)==1,old;s=s.replace(old,new,1)
(d/'c-order.patch').write_text(''.join(difflib.unified_diff(a.splitlines(True),s.splitlines(True),fromfile='a/certify.py',tofile='b/certify.py')));p.write_text(s)
