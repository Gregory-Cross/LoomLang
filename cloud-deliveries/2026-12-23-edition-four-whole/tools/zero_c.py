"""The row shl.zero in the runtime of compiled programs. usage: zero_c.py TREE"""
import sys
from pathlib import Path
R = Path(sys.argv[1])/"compiler/m2/runtime"
def edit(f, *ps):
    t = (R/f).read_bytes().decode()
    for a, b in ps: assert t.count(a) == 1, (f, t.count(a), a[:90]); t = t.replace(a, b)
    (R/f).write_bytes(t.encode())
edit("a4_nat.h",
 ("/* The rows that have a price of their own. DIVMOD has three, any other operation one. */\ntypedef enum { A4_ONE,A4_ZERO_DIVISOR,A4_SHORT,A4_FUNDED } a4_row;", "/* The rows that have a price of their own. DIVMOD has three, SHL two, any other operation one. */\ntypedef enum { A4_ONE,A4_ZERO_DIVISOR,A4_SHORT,A4_FUNDED,A4_ZERO_SHIFTED } a4_row;"),
 ("{lo,hi}, all of lo..hi, or 1 and all of lo..hi.", "{lo,hi} or all of lo..hi."), ("typedef enum { A4_PAIR,A4_INTERVAL,A4_POINT_INTERVAL } a4_form;", "typedef enum { A4_PAIR,A4_INTERVAL } a4_form;"),
 ("     SHL           size (2,b-1,0,AMOUNT), and (1,0,0,ZERO_TEST) if a = 1; emission (1,0,a-1,COPY), nothing if x = 0\n", "     A4_ZERO_SHIFTED   no size pass, and no digit is read\n     SHL           size (2,b-1,0,AMOUNT); emission (1,0,a-1,COPY)\n"),
 ("A4_AMOUNT,A4_ZERO_TEST,A4_COPY }", "A4_AMOUNT,A4_COPY }"),
 ("/* a and b are the widths of the operands in order. zero: the divisor is the number 0.", "/* a and b are the widths of the operands in order. zero: the divisor, or the number to be shifted left, is 0."),
 ("     SHL                     max(a,b) > M/64  or", "     SHL, zero               max(a,b) > M/64\n     SHL                     max(a,b) > M/64  or"),
 ("/* A shift, once its amount has been read.", "/* A shift, once its amount has been read. nat_size_shl is for x > 0."))
edit("a4_nat.c",
 ("    /* SHL first: b >= bits(W)+2 proves", "    /* A left shift of a number above 0 first: b >= bits(W)+2 proves"),
 ("    if (op==A4_SHL && b>=2 && b-2>=grant) {", "    if (op==A4_SHL && !zero && b>=2 && b-2>=grant) {"),
 ("        q->form=a==1 ? A4_POINT_INTERVAL : A4_INTERVAL;\n", "        q->form=A4_INTERVAL;\n"),
 ("    case A4_SHL: {\n", "    case A4_SHL: {\n        if (zero) { row=A4_ZERO_SHIFTED; R=1; p=width(2*(R+2)); T=4*p; gamma=1; c=1; break; } /* one digit is written, whatever the amount */\n"),
 ("gamma=b+1+R;\n", "gamma=b+R;\n"),
 ("        if (a==1 && b>1) form=A4_POINT_INTERVAL; /* at b==1 the widths are 1 and 2 */\n", ""),
 ("     SHL            2^(b+1) + 3a+2b-1 + 4p         <=", "     SHL, zero      a+b+2 + 4p\n     SHL            2^(b+1) + 3a+2b-2 + 4p         <="),
 ("at b = D-1 already 2^(b+1)+3a+2b-1 > M.", "at b = D-1 already 2^(b+1)+3a+2b-2 > M."),
 ("so it fits as R does. Only a header a = 1 can stand for zero, and only then x is read. */", "so it fits as R does. x isn't 0: that shift has a row of its own and no size pass. */"),
 ("""    if (q->a==1) {
        a4_reads(ctx,1,0,0,A4_ZERO_TEST);
        if (!word(x,0)) return (a4_shift){1,amount,true};
    }
""", "    (void)x;\n"))
edit("a4_event.h",
 ('"amount","zero-test","copy"}', '"amount","copy"}'), ('p->op==DIVMOD?divisions[e->u.row]:".natural\\"");', 'p->op==DIVMOD?divisions[e->u.row]:e->u.row==A4_ZERO_SHIFTED?".zero\\"":".natural\\"");'),
 ("""    a4_form form=e->u.form;
    if (form==A4_PAIR)""", "    if (e->u.form==A4_PAIR)"),
 ("""    if (image && !e->short_point && !e->short_lo) form=A4_INTERVAL; /* the point and the lower end are one piece */
    P(form==A4_INTERVAL?"{\\"kind\\":\\"interval\\",\\"lower\\":":"{\\"kind\\":\\"point-interval\\",\\"lower\\":"); end(l,r,e,false,image);
    if (form==A4_POINT_INTERVAL) { P(",\\"point\\":"); N(image?e->short_point:1); }
""", """    P("{\\"kind\\":\\"interval\\",\\"lower\\":"); end(l,r,e,false,image);
"""),
 ("    bool point=e->u.form==A4_POINT_INTERVAL && (e->short_point || e->short_lo);\n", ""), ("(point?e->short_point:e->short_lo)?", "e->short_lo?"),
 ("if (point) N(e->short_point); else end(l,r,e,false,true);", "end(l,r,e,false,true);"),
 ("    e->short_point=q->form==A4_POINT_INTERVAL?a1_short(c,r->spent.c+1):0;\n", ""), ("e->certified || q->form==A4_POINT_INTERVAL || q->lo!=q->hi", "e->certified || q->lo!=q->hi"), ("|| e->short_point || (e->certified", "|| (e->certified"),
 ("/* The member `primitive`.", """/* Zero shifted left. No digit is read, and the 0 is a formed one. */
static void zero_publication(line *l,const event *e,bool stage) {
    P("{\\"binary_digits\\":\\"0\\","); digit_ranges(l,e,1); P(",\\"natural\\":0,"); if (stage) P("\\"phase\\":\\"Stage\\",");
    P("\\"reference\\":"); ref(l,e->box); P(",\\"width\\":1}");
}
/* The member `primitive`."""),
 ("    block *x=e->x,*y=e->y;\n    const a4_quote *q=&e->u;\n    if (q->c) {\n        e->wide[0]=1; e->wide[1]=x->width; /* of a short division */", "    block *x=e->x,*y=e->y;\n    const a4_quote *q=&e->u;\n    if (q->c) {\n        e->wide[0]=1; e->wide[1]=x->width; /* of a short division. A shifted zero has no use for them */"),
 ("    bool made=op==A4_MUL?", "    bool made=q->row==A4_ZERO_SHIFTED?true: /* what a1_reserve gives is 0 */\n              op==A4_MUL?"),
 ("for a division also whether the divisor is zero, and for a left shift the width\n   of the work that is left.", "for a division also whether the divisor is zero, and for a left shift whether x\n   is, and the width of the work that is left."),
 ("op==A4_DIVMOD && m1_nat_zero(&y->n),", "op==A4_DIVMOD?m1_nat_zero(&y->n):op==A4_SHL && m1_nat_zero(&x->n),"))
edit("a1.h", ("size_t short_lo,short_hi,short_point;", "size_t short_lo,short_hi;"), ("/* a division whose headers give both parts of the price: by zero, or by a longer number */", "/* an event whose headers give both parts of the price: a division by zero or by a longer number, and zero shifted left */"))
edit("a1_records.c", ("    if (e->divided) { division_publication(l,e,stage); return; }\n", "    if (e->divided) { division_publication(l,e,stage); return; }\n    if (e->route==PARTED) { zero_publication(l,e,stage); return; }\n"))
