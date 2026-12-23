"""Wrong versions of the check. Each is a list of edits (old, new) of the integrated text, each old text occurring once. A name with 'today:' is an
edit of today's text."""
KIND = "    if (k!=l) return k<l?-1:1;\n    if (k==0) return nat_compare(c->value+i,c->value+j);\n"
def descriptor(field): return "        d=strcmp(a->%s,b->%s);\n        if (d) return d;\n" % (field, field)
LOOP = "    for (size_t i=0;i<n;++i) if (!descend(r,c,i,CHECKED)) return false;\n"
LABELS = """#ifdef LOOM_A3
        if (!check_insert_result(r,enter_ordered_text(&c->keys,i,o->pool[i].key),"catalogue: a label occurs twice")) return false;
#else
        if (!enter_text(&c->keys,i,o->pool[i].key)) return fail(r,"catalogue: a label occurs twice");
#endif
"""
FINISH = "            if (!(done==MADE?make_block(r,c,i):enter_content(r,c,i))) return false;\n"
CYCLE = '        if (c->state[child]==OPEN) return fail(r,"catalogue: an entry contains itself");\n'
MISSING = 'if (done==CHECKED && !find_text(&c->keys,o->slots[slot],c->entry+slot)) return fail(r,"catalogue: a slot names no entry");'
SLOTS = "        int d=check_number(c->entry[a->first+k2],c->entry[b->first+k2]);\n"
LEFT = "        if (check_height(x,x->link[j].child[1])>check_height(x,x->link[j].child[0]))\n            p->child[0]=check_rotate(x,j,0);\n"
RIGHT = "        if (check_height(x,x->link[j].child[0])>check_height(x,x->link[j].child[1]))\n            p->child[1]=check_rotate(x,j,1);\n"
FIX = "    p->height=1+(a>b?a:b);\n"
ROTATE = "    p->child[1-d]=q->child[d];\n    q->child[d]=i;\n"
HANDLES_HEAD = "    for (size_t i=0;i<o->admission_count;++i)\n#ifdef LOOM_A3\n"
LABELS_HEAD = "    for (size_t i=0;i<n;++i)\n" + LABELS
ROOTS = """    for (size_t i=0;i<o->admission_count;++i)
        if (!find_text(&c->keys,o->admissions[i].reference,&target)) return fail(r,"catalogue: a handle names no entry");
"""
LITERALS = """    for (size_t i=0;i<r->im->written_count;++i)
        if (!find_text(&c->keys,r->im->nodes[r->im->written[i]].literal,c->literal+i)) return fail(r,"catalogue: a literal names no entry");
"""
RESERVED = """    for (size_t i=0;i<o->builtin_count;++i)
        if (!find_text(&c->keys,o->builtin[i],c->reserved+i)) return fail(r,"catalogue: a reserved label names no entry");
"""
SAME = "    if (is_natural(a) || is_natural(b)) return is_natural(a) && is_natural(b) && m1_nat_equal(c->value+i,c->value+k);\n"
EDITS = {
    # what is equal
    "today:hash-only": None, # below
    "empty-tuple-taken-for-zero": [(KIND, "    if ((!k && l==1 && !b->arity && m1_nat_zero(c->value+i)) || (k==1 && !l && !a->arity && m1_nat_zero(c->value+j))) return 0;\n" + KIND)],
    "kind-ignored-case-tuple": [("    return is_natural(a)?0:a->choice?2:1;\n", "    return is_natural(a)?0:1;\n")],
    "choice-ignored": [("        int d=strcmp(a->choice,b->choice);\n        if (d) return d;\n        d=", "        int d=")],
    "count-ignored": [(descriptor("count"), "")],
    "number-ignored": [(descriptor("number"), "")],
    "descriptor-ignored": [("        int d=strcmp(a->choice,b->choice);\n        if (d) return d;\n"+descriptor("count")+descriptor("number"), "")],
    "arity-ignored": [("    return check_number(a->arity,b->arity);\n", "    return 0;\n")],
    "last-slot-ignored": [("    for (size_t k2=0;k2<n;++k2) {\n", "    for (size_t k2=0;k2+1<n || (k2<n && n==1);++k2) {\n")],
    "slots-as-a-set": [(SLOTS, "        size_t s=c->entry[a->first+k2],t=c->entry[b->first+k2];\n        if (n==2) { size_t u=c->entry[a->first+1-k2],v=c->entry[b->first+1-k2]; s=k2?(s>u?s:u):(s<u?s:u); t=k2?(t>v?t:v):(t<v?t:v); }\n        int d=check_number(s,t);\n")],
    "written-labels-compared": [(SLOTS, "        int d=strcmp(x->r->o->slots[a->first+k2],x->r->o->slots[b->first+k2]);\n")],
    "slots-by-address": [(SLOTS, "        int d=(x->r->o->slots[a->first+k2]>x->r->o->slots[b->first+k2])-(x->r->o->slots[a->first+k2]<x->r->o->slots[b->first+k2]);\n")],
    "spelling-compared": [(KIND, KIND.replace("return nat_compare(c->value+i,c->value+j);", "{ if (!a->bits!=!b->bits) return a->bits?1:-1; return nat_compare(c->value+i,c->value+j); }"))],
    "lowest-limb-only": [(KIND, KIND.replace("nat_compare(c->value+i,c->value+j)", "check_number(c->value[i].limbs[0],c->value[j].limbs[0])"))],
    "highest-limb-only": [(KIND, KIND.replace("nat_compare(c->value+i,c->value+j)", "check_number(c->value[i].limbs[c->value[i].count-1],c->value[j].limbs[c->value[j].count-1])"))],
    "limb-count-only": [(KIND, KIND.replace("nat_compare(c->value+i,c->value+j)", "check_number(c->value[i].count,c->value[j].count)"))],
    "one-side-limbs-reversed": [(KIND, KIND.replace("return nat_compare(c->value+i,c->value+j);", "{ const m1_nat *u=c->value+i,*v=c->value+j; if (u->count!=v->count) return u->count<v->count?-1:1;\n        for (size_t q=0;q<u->count;++q) if (u->limbs[q]!=v->limbs[v->count-1-q]) return u->limbs[q]<v->limbs[v->count-1-q]?-1:1;\n        return 0; }"))],
    "limbs-from-the-lowest": [(KIND, KIND.replace("return nat_compare(c->value+i,c->value+j);", "{ const m1_nat *u=c->value+i,*v=c->value+j; if (u->count!=v->count) return u->count<v->count?-1:1;\n        for (size_t q=0;q<u->count;++q) if (u->limbs[q]!=v->limbs[q]) return u->limbs[q]<v->limbs[q]?-1:1;\n        return 0; }"))],
    "binary-read-from-the-highest": [("for (size_t j=0;j<width;++j) if (e->bits[j]=='1')", "for (size_t j=0;j<width;++j) if (e->bits[width-1-j]=='1')")],
    # what is named first, and what is looked at
    "handles-before-labels": [(LABELS_HEAD, ""), ("    for (size_t i=0;i<n;++i) if (!descend(", LABELS_HEAD + "    for (size_t i=0;i<n;++i) if (!descend(")],
    "contents-after-all-walks": [(FINISH, "            if (done==MADE && !make_block(r,c,i)) return false;\n"), (LOOP, LOOP + "    for (size_t i=0;i<n;++i) if (!enter_content(r,c,i)) return false;\n")],
    "values-before-cycles": [(CYCLE, "        if (c->state[child]==OPEN) { c->entered[0]=1; ++c->next[i]; continue; }\n"), (LOOP, LOOP + '    if (n && c->entered[0]) return fail(r,"catalogue: an entry contains itself");\n')],
    "cycle-before-missing": [(MISSING, "if (done==CHECKED && !find_text(&c->keys,o->slots[slot],c->entry+slot)) { c->entered[0]=1; ++c->next[i]; continue; }"), (LOOP, LOOP + '    if (n && c->entered[0]) return fail(r,"catalogue: a slot names no entry");\n')],
    "slots-from-the-right": [("        size_t slot=e->first+c->next[i];\n        if (done==CHECKED", "        size_t slot=e->first+e->arity-1-c->next[i];\n        if (done==CHECKED")],
    "entries-from-the-last": [(LOOP, "    for (size_t i=n;i-->0;) if (!descend(r,c,i,CHECKED)) return false;\n")],
    "reachable-entries-only": [(LOOP, "    { size_t at; for (size_t i=0;i<o->admission_count;++i) if (find_text(&c->keys,o->admissions[i].reference,&at) && !descend(r,c,at,CHECKED)) return false;\n    for (size_t i=0;i<r->im->written_count;++i) if (find_text(&c->keys,r->im->nodes[r->im->written[i]].literal,&at) && !descend(r,c,at,CHECKED)) return false;\n    for (size_t i=0;i<o->builtin_count;++i) if (find_text(&c->keys,o->builtin[i],&at) && !descend(r,c,at,CHECKED)) return false; }\n")],
    "cycle-not-seen-when-direct": [(CYCLE, CYCLE.replace("==OPEN)", "==OPEN && child!=i)").rstrip("\n") + "\n        if (child==i) { ++c->next[i]; continue; }\n")],
    "shared-entry-taken-for-a-cycle": [(CYCLE, CYCLE.replace("c->state[child]==OPEN", "c->state[child]!=NEW && done==CHECKED"))],
    "only-the-offered-handle-resolved": [(ROOTS, "")],
    "offered-handle-required": [("    if (!r->unmapped) (void)find_text", '    if (r->unmapped) return fail(r,"catalogue: a handle names no entry");\n    if (!r->unmapped) (void)find_text')],
    "literals-not-looked-up": [(LITERALS, LITERALS.replace("return fail(r,\"catalogue: a literal names no entry\")", "c->literal[i]=0"))],
    "reserved-before-literals": [(RESERVED, ""), (LITERALS, "#ifdef LOOM_A3\n" + RESERVED + "#endif\n" + LITERALS)],
    # the tree
    "left-double-rotation-missing": [(LEFT, "")],
    "right-double-rotation-missing": [(RIGHT, "")],
    "rotation-loses-a-child": [(ROTATE, "    p->child[1-d]=0;\n    q->child[d]=i;\n")],
    "single-rotation-wrong-way": [("        return check_rotate(x,i,1);\n", "        return check_rotate(x,p->child[0],0);\n")],
    "root-not-moved": [("        *p=check_balance(x,*p);\n", "        size_t top=check_balance(x,*p); if (depth) *p=top;\n")],
    "height-never-updated": [(FIX, "    (void)a; (void)b; if (!p->height) p->height=1;\n")],
    "only-the-parent-balanced": [("    while (depth) {\n        p=path[--depth];\n", "    if (depth) {\n        p=path[--depth];\n")],
    "find-goes-the-other-way": [("        at=x->order.link[at].child[d>0];\n", "        at=x->order.link[at].child[d<0];\n")],
    "labels-by-first-byte": [("    return strcmp(x->text[i],x->text[j]);\n", "    return (unsigned char)*x->text[i]-(unsigned char)*x->text[j];\n")],
    "labels-by-signed-bytes": [("    return strcmp(x->text[i],x->text[j]);\n", "    const signed char *u=(const signed char *)x->text[i],*v=(const signed char *)x->text[j];\n    while (*u && *u==*v) ++u,++v;\n    return *u-*v;\n")],
    "value-index-not-freed": [("check_close(&c->contents);\n", "\n")],
}
EDITS["hash-only"] = [(SAME, "    return content_hash(r,c,i)==content_hash(r,c,k);\n" + SAME)]
EDITS["low-half-of-hash"] = [(SAME, "    return !((content_hash(r,c,i)^content_hash(r,c,k))&0xffffffffu);\n" + SAME)]
del EDITS["today:hash-only"]
TODAY = ("hash-only", "low-half-of-hash")
