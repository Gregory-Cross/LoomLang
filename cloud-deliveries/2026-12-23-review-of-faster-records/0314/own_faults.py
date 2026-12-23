"""Twelve faults of the writer of records, planted only in what a program writes. id: (file, old text (occurs once), new text, what it is)."""
R, A, C, O = "a1_records.c", "a1_analysis.h", "a1_case.h", "a1_order.h"
OWN = {
"F01": (R, 'S(p->op==ADD?"max(0,bits(left+right)-C)"', 'S(p->op!=ADD?"max(0,bits(left+right)-C)"', "condition turned: the symbolic deficit of add for sub and back"),
"F02": (R, 'P(",\\"operands\\":["); ref(l,e->x); P(","); ref(l,e->y);', 'P(",\\"operands\\":["); ref(l,e->y); P(","); ref(l,e->x);', "second operand's name for the first, only in the evidence of a refused work"),
"F03": (R, 'P(",\\"site\\":"); S(p->site); P(",\\"visit\\":"); N(r->im->visits[e->i]); P("}");\n        MARK(to);\n    } else', 'P(",\\"site\\":"); S(p->site); P(",\\"visit\\":"); N(1); P("}");\n        MARK(to);\n    } else', "the member stop of a scheduled stop says visit 1 always: wrong for later visits only"),
"F04": (R, 'S(!hi?"sufficient":lo?"short":"undetermined");', 'S(!hi?"sufficient":lo==hi?"short":"undetermined");', "a sure deficit of unknown size is called undetermined"),
"F05": (R, 'P(",\\"phase\\":\\"OperandObtained\\",\\"position\\":"); N(j+1);', 'P(",\\"phase\\":\\"OperandObtained\\",\\"position\\":"); N(j<2?j+1:2);', "wrong list position, only from the third slot of a tuple on"),
"F06": (R, 'P(",\\"obtained_reference\\":"); ref(l,e->box);', 'P(",\\"obtained_reference\\":"); ref(l,e->box->id.pool?e->box:e->x);', "a get names the tuple for the part, only if the part is a formed value"),
"F07": (R, 'P(",\\"obtained_reference\\":"); ref(l,t->slot[position-1]);', 'P(",\\"obtained_reference\\":"); if (t->slot[position-1]->id.pool) S(t->slot[position-1]->id.pool); else ref(l,t->slot[position-1]);', "a built-in or canonical part of a printed value loses its tag"),
"F08": (R, 'P("\\"unreached\\",\\"route\\":"); S(p->op==ADD?"natural-add":"natural-sub");', 'P("\\"unreached\\",\\"route\\":"); S(p->op==SUB?"natural-add":"natural-sub");', "names of add and sub exchanged, only in a scheduled stop under the hold"),
"F09": (A, 'for (size_t n=r->open;n-- && subject_line(r,f,r->im->subjects+n,', 'for (size_t n=0;n<r->open && subject_line(r,f,r->im->subjects+n++,', "order: cuts of open subjects from the outermost in, seen only with two open"),
"F10": (R, 'P(",\\"bound_by_commit\\":"); N(f->bound);', 'P(",\\"bound_by_commit\\":"); N(f->caller?f->bound:1);', "a read of a parameter names commit 1 in the first frame, wrong only after a jump of the entry definition"),
"F11": (O, 'P(",\\"contributions\\":"); pair(l,x,y);', 'P(",\\"contributions\\":"); pair(l,y,x);', "exchanged numbers in a comparison of wrong kinds, seen only with unequal widths"),
"F12": (R, '        if (comma) P(",");\n        completed(l,r,f,site,j+1,primitive);', '        if (comma || j) P(",");\n        completed(l,r,f,site,j+1,primitive);', "comma by place instead of by what was written before"),
}
# F12 was frozen as `if (j)`: gcc refuses that, since `comma` is then set and never read (-Werror). The text above says the same of every run. All other rows are as frozen (EXPECTED.sha256).
