/* The comparison of two naturals (S3 A09 to A11, E3). a1_runtime.c includes this file for the event, a1_records.c for its spelling. */
#ifdef A1_ORDER_PRINTER
static const struct { const char *name; size_t count; } built_in_choices[]={{"option",2},{"order",3},{"truth",2}}; /* by tag */
enum { BUILT_IN_CHOICES=sizeof built_in_choices/sizeof *built_in_choices };
/* The price stands before the headers, also that of a wrong kind. */
static void order_price(line *l,const event *e) {
    size_t x=e->x->width,y=e->y->width;
    P("\"b8_price\":{\"R\":");
    if (e->route==WRONG_KIND) {
        P("0,\"T\":0,\"alpha\":"); N(x+y); P(",\"contributions\":"); pair(l,x,y); P(",\"gamma\":1,\"route\":\"wrong-kind\"},");
        return;
    }
    const a1_quote *q=&e->q;
    N(q->R); P(",\"T\":"); N(q->T); P(",\"a\":"); N(x); P(",\"alpha\":"); N(x+y); P(",\"b\":"); N(y);
    P(",\"gamma\":"); N(x==y?1+2*x:1); P(",\"m\":"); N(q->m); P(",\"p\":"); N(q->p); P(",\"route\":\"natural-compare\"},");
}
static void order_publication(line *l,const event *e,bool stage) {
    const block *b=e->box;
    P("{\"construction\":"); N(e->request.c);
    P(",\"header\":{\"alternative\":"); N(b->tag.number); P(",\"choice\":"); S(built_in_choices[b->tag.choice].name);
    P(",\"count\":"); N(built_in_choices[b->tag.choice].count); HIT(",\"kind\":\"case\"}");
#ifdef LOOM_A4
    P(",\"order_witness\":{"); digit_ranges(l,e,0); P(",");
#else
    P(",\"order_witness\":{\"digit_reads\":["); append(l,e->reads.data,e->reads.length); P("],");
#endif
    if (e->x->width==e->y->width) {
        P("\"first_difference\":"); if (e->read) N(e->index); else P("null");
        P(",\"method\":\"digits\"");
    } else { P("\"method\":\"width\",\"widths\":"); pair(l,e->x->width,e->y->width); }
    P("},\"payload_source\":{\"kind\":\"admitted-empty-tuple\",\"reference\":"); ref(l,b->slot[0]); P("}");
    if (stage) P(",\"phase\":\"Stage\"");
    P(",\"reference\":"); ref(l,b); P(",\"slots\":["); ref(l,b->slot[0]); P("]}");
}
/* The member `primitive` of an event on two naturals. */
static void order_primitive(line *l,const event *e,bool ok) {
    if (!ok) { P(",\"primitive\":{\"position_check\":\"unreached\",\"result_source\":\"unreached\",\"route\":\"unreached\"}"); return; }
    P(",\"primitive\":{\"result_source\":{\"kind\":\"order-case\",\"reference\":"); ref(l,e->box); P("},\"route\":\"natural-compare\"}");
}
#else
/* W = a+b+3+4p+g with p = bits(2(a+b+2)), and g = 1 if the widths differ, else 1+2m. C = 2, for the header and one slot.
   The bound on m keeps every sum here inside a size_t: W <= 4m+4+4*64. */
static bool order_quote(size_t a,size_t b,a1_quote *q) {
    size_t m=a>b?a:b;
    if (!a || !b || m>(SIZE_MAX-4*sizeof(size_t)*8-8)/6) return false;
    size_t p=bits(2*(a+b+2));
    *q=(a1_quote){.a=a,.b=b,.m=m,.p=p,.R=3,.T=4*p,.w=a+b+3+4*p+(a==b?1+2*m:1)};
    return true;
}
/* One digit, read and recorded. */
static unsigned order_digit(event *e,unsigned position,size_t i) {
    const block *b=position==1?e->x:e->y;
    unsigned v=(b->n.limbs[i/32]>>(i%32))&1u;
    a1_bit(e,position,i,v);
    return v;
}
/* The quote reads the two headers. Both parts of the price are checked at once and nothing is held before that. Then the line of a possible
   stop, which says nothing about a digit, and the whole hold. Only now are digits read, and only if the widths are equal: from the highest
   pair down, position 1 before position 2, up to the first difference. The result is a fresh block over the empty tuple that the profile
   admits, borrowed until the commit. It gets the next number, as a tuple does. */
static bool compare(run *r,activation *f,event *e) {
    const node *s=r->im->nodes+e->i;
    size_t at=r->im->nodes[s->args[0]].dest;
    const ticket *t=owner(r,f,f->cells+at,at,"read");
    if (!t) return false;
    at=r->im->nodes[s->args[1]].dest;
    const ticket *u=owner(r,f,f->cells+at,at,"read");
    if (!u) return false;
    const block *x=e->x=t->box,*y=e->y=u->box;
    if (!r->none) return fail(r,"a comparison in a profile without none");
    if (x->width>=SIZE_MAX-y->width) return A1_LIMITED(r,e->i,QUOTE,"quote capacity");
    if (x->kind!=A1_NATURAL || y->kind!=A1_NATURAL) return retain_none(r,f,e,x->width+y->width+1);
    if (!order_quote(x->width,y->width,&e->q)) return A1_LIMITED(r,e->i,QUOTE,"quote capacity");
    e->route=ORDERED;
    e->request=(pair_t){e->q.w,2};
    if (e->request.w>SIZE_MAX-r->spent.w || e->request.c>SIZE_MAX-r->spent.c) return A1_LIMITED(r,e->i,ACCOUNT,"account capacity");
    e->deficit=(pair_t){a1_short(r->o->work,r->spent.w+e->request.w),a1_short(r->o->construction,r->spent.c+e->request.c)};
    if (e->deficit.w || e->deficit.c) { e->state=e->deficit.w?WORK:CONSTRUCTION; return true; }
    if (!prepare_stop(r,f,e)) return false;
    if (STOPPED(e)) return true;
    size_t number=x->width<y->width?A1_LESS:x->width>y->width?A1_GREATER:A1_EQUAL;
    for (size_t i=number==A1_EQUAL?x->width:0;i-->0;) {
        unsigned v=order_digit(e,1,i);
        unsigned w=order_digit(e,2,i);
        if (v==w) continue;
        e->read=true; e->index=i;
        number=v<w?A1_LESS:A1_GREATER;
        break;
    }
    /* Digits over the limit of a record are no stop after the hold: the event goes on, and ends at its paid record. */
    if (e->reads.failed && !e->reads.over) { e->state=HOST; return true; }
    block *b=e->box=allocate_block(1);
    if (!b) { e->state=HOST; return true; }
    b->kind=A1_CASE; b->width=1;
    b->tag=(struct case_tag){A1_ORDER,number};
    b->slot[0]=r->none->slot[0];
    return name_content(r,e,b);
}
#endif
