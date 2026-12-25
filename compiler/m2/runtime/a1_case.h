/* What E3 adds for a case that the program forms and for a let (S3 A06, lines 50 to 56 and 72 to 74). a1_records.c includes the first
   two parts for the spelling, a1_runtime.c the third. All are in images of E3 only.
   A case is formed by `form`, as a tuple of one slot is, at the same price. Its tag stands in the node: the reader has turned the name
   into the number of the image's table, and nothing looks a name up again. */
#ifdef A1_LET_PRINTER
/* The record of a let, between the return of its first part and the move of the value into the binder. It is no event: it has no visit and no
   price. The whole line is ready before it is sent, and it is published then. Nothing here changes an owner. */
bool a1_extension(run *r,const activation *f,const node *s,const ticket *t) {
    A1_NO_LINE(true);
    const m1_offer *o=r->o;
    line out={0},*l=&out;
    out.limit=A1_RECORD_BYTES; out.at_limit="record bytes";
    A1_WATCH(l,r,12);
    P("{\"activation\":"); N(f->number); P(",\"available\":"); available(l,r,r->spent); P(",\"batch\":"); S(o->batch);
    P(",\"binder\":"); S(s->site); P(",\"bound_at_prefix\":"); N(r->prefix); P(",\"committed_prefix\":"); N(r->prefix);
    P(",\"definition\":"); S(s->definition); P(","); supplier(l,r,f,t,"initializer_");
    P(",\"kind\":\"private-structure\",\"let_site\":{"); loc(l,s); P("},\"observer\":"); S(o->observer);
    P(",\"occurrence\":"); S(s->occ); P(",\"reference\":"); ref(l,t->box); P(",\"site\":"); S(s->site);
    P(",\"start\":"); S(o->start); P(",\"start_context\":"); context(l,r); P(",\"transition\":\"let-extension\"}");
    return finish_line(r,l,"record storage");
}
#elif defined A1_CASE_PRINTER
/* The tag of a case, with the name from the image's table. A count can be longer than a machine word, so it is a text. */
static void tag_members(line *l,const run *r,size_t choice,size_t number) {
    const m1_choice *c=r->im->choices+choice;
    P("\"alternative\":"); N(number); P(",\"choice\":"); S(c->name); P(",\"count\":"); P(c->count);
}
static void case_header(line *l,const run *r,const block *b) {
    P("{"); tag_members(l,r,b->tag.choice,b->tag.number); P(",\"kind\":\"case\"}");
}
static void case_publication(line *l,const run *r,const event *e,bool stage) {
    const block *b=e->box;
    P("{\"header\":"); case_header(l,r,b); HIT("");
    if (stage) P(",\"phase\":\"Stage\"");
    P(",\"reference\":"); ref(l,b); P(",\"slots\":["); ref(l,b->slot[0]); P("]}");
}
#else
/* The account of memory: what a live formed value takes is at most 92 bytes for each unit of construction that it paid, and nothing is left of
   it when it dies. A natural pays its width and has a word for each 32 digits, a tuple pays 1 and 1 for each slot, a case pays 2. */
_Static_assert(sizeof(block)+sizeof(uint32_t)<=92 && sizeof(block)<=92 && sizeof(block *)<=92 && sizeof(block)+sizeof(block *)<=2*92,
               "a formed value costs more than it pays for");
/* `owner` has tested the value's cell, ticket and block. The move takes no new ticket and no new owner, so an empty binder is all that is
   left to test, in both builds. If the line can't be stored or sent, the value stays in its temporary and the binder stays empty: the sweep
   releases the value there. */
static bool extend(run *r,const activation *f,const node *s,ticket *t) {
    if (f->cells[s->binding].box) return fail(r,a1_cell_full(f->call,s->binding));
    if (!a1_extension(r,f,s,t)) return false;
    t->bound=r->prefix;
    return true;
}
/* The tag of a written case names a row of the image's table, and one of its alternatives. No other site has a tag. An analysis has a choice
   and arms, which valid_analysis looks at, and rules have two counts, which valid_rules looks at. */
static bool valid_tag(const image *im,const node *p) {
    if (p->op>=ANALYSIS) return true;
    if (p->op!=CASE) return !p->choice && !p->alternative;
    char number[3*sizeof(size_t)+1];
    if (p->choice>=im->choice_count) return false;
    snprintf(number,sizeof number,"%zu",p->alternative);
    return by_length(number,im->choices[p->choice].count)<0;
}
#endif
