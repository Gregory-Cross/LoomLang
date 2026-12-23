"""propose.py BASECOPY OUTDIR : five PROPOSED writers, each one edit of calls.py. Each old text must occur once."""
import sys,shutil,pathlib
base,out=map(pathlib.Path,sys.argv[1:3])
V={
"p1_ticket_table":[('return dict(T=checked_sum(entry["ticket_chain"], 1)','return dict(T=checked_sum(entry["ticket_chain"], 2)')],
"p2_two_declarations":[('''    lines = ['#include "a1.h"', f'ticket loom_a1_tickets[{bounds["T"]}]={{0}};',
             f"uint64_t loom_a1_visits[{len(nodes)}]={{0}};",''','''    lines = ['#include "a1.h"', f"uint64_t loom_a1_visits[{len(nodes)}]={{0}};",
             f'ticket loom_a1_tickets[{bounds["T"]}]={{0}};',''')],
"p3_cells_reversed":[('''        definitions, nodes, order = resolve(read(data))
''','''        definitions, nodes, order = resolve(read(data))
        if all(node.op in ("entry", "local", "literal", "add", "sub", "tuple", "get", "length") for node in nodes):
            nodes = tuple(node if i == 0 else replace(node, destination=definitions[0].cells - node.destination) for i, node in enumerate(nodes))
''')],
"p4_comment_line":[('''    source = ("\\n".join(lines) + "\\n").encode()
    # The very tree''','''    lines.insert(1, "/* printed by calls.py */")
    source = ("\\n".join(lines) + "\\n").encode()
    # The very tree''')],
"p5_diagnostics_first":[('''    for f in range(len(definitions)):
        if f or called:
            lines.append(f"static bool definition_''','''    lines.extend(print_diagnostics(definitions, nodes))
    for f in range(len(definitions)):
        if f or called:
            lines.append(f"static bool definition_'''),('''return root(r); }")
    lines.extend(print_diagnostics(definitions, nodes))
''','''return root(r); }")
''')],
"p6_blank_in_rows":[('return "{" + ",".join(str(column) for column in columns) + "},"','return "{" + ", ".join(str(column) for column in columns) + "},"')],
}
for n,edits in V.items():
    shutil.rmtree(out/n,ignore_errors=True);shutil.copytree(base/"compiler",out/n/"compiler")
    f=out/n/"compiler/m2/machine/calls.py";t=f.read_bytes().decode()
    for a,b in edits:
        assert t.count(a)==1,(n,t.count(a));t=t.replace(a,b)
    f.write_bytes(t.encode())
