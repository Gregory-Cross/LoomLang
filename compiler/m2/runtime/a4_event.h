/* What E4 adds: the operations that have a row of table E4-b. a1_records.c includes the first part for the spelling, a1_runtime.c the second. Both
   are in images of E4 only. The numbers are made in a4_nat.c. */
#ifdef A4_PRINTER
/* The Stage and the publication of a commit both show the binary digits, so a longer number fits in no record. A shorter one can be too long as well, since both show
   the number in decimal too: about 1.536 million binary digits is the most. Its run ends at the finished line, before it is sent, with the same words. */
bool a4_printable(size_t width) { return width<=A1_RECORD_BYTES/2; }
/* An access keeps only the ends of each range. A pass goes over its digits one by one in one direction, so the last one that it reports is the end. */
static digit_range *range(event *e,unsigned position,a4_sweep sweep,size_t first) {
    digit_pass *d=e->pass+e->emitting;
    for (size_t k=0;k<d->count;++k) if (d->at[k].position==position && d->at[k].sweep==sweep) return d->at+k;
    d->at[d->count]=(digit_range){position,sweep,first,first};
    return d->at+d->count++; /* no row has more than A4_RANGES pairs of an operand and a sweep in one pass (table of a4_nat.h) */
}
void a1_bit(void *data,unsigned position,size_t i,unsigned v) {
    event *e=data;
    (void)v;
    range(e,position,e->route==ORDERED?A4_COMPARE:A4_COLUMN,i)->last=i;
}
void a4_reads(void *data,unsigned position,size_t first,size_t last,a4_sweep sweep) { range(data,position,sweep,first)->last=last; }
static void digit_ranges(line *l,const event *e,size_t emitting) {
    static const char *const sweeps[]={"column","dividend","compare","divisor","remainder-emission","amount","copy"};
    const digit_pass *d=e->pass+emitting;
    P("\"digit_ranges\":[");
    for (size_t k=0;k<d->count;++k) {
        const digit_range *g=d->at+k;
        if (k) P(",");
        P("{\"first\":"); N(g->first); P(",\"last\":"); N(g->last); P(",\"position\":"); N(g->position);
        P(",\"reference\":"); ref(l,g->position==1?e->x:e->y); P(",\"sweep\":"); S(sweeps[g->sweep]); P("}");
    }
    P("]");
}
static void row_name(line *l,const event *e,const node *p) {
    static const char *const divisions[]={"",".zero\"",".short\"",".funded\""}; /* by a4_row */
    P("\""); P(op(p->op)); P(e->route==WRONG_KIND?".wrong-kind\"":p->op==DIVMOD?divisions[e->u.row]:e->u.row==A4_ZERO_SHIFTED?".zero\"":".natural\"");
}
/* The price stands before the headers, also that of a wrong kind. A certified stop has formed no price. */
static void row_price(line *l,const event *e,const node *p) {
    const a4_quote *q=&e->u;
    size_t x=e->x->width,y=e->y->width;
    P("\"e4_price\":{");
    if (e->route==WRONG_KIND) {
        P("\"R\":0,\"T\":0,\"alpha\":"); N(x+y); P(",\"contributions\":"); pair(l,x,y); P(",\"gamma\":1,\"route\":"); row_name(l,e,p); P("},");
        return;
    }
    if (p->op==DIVMOD && q->row!=A4_ZERO_DIVISOR) { P("\"K\":"); N(x>=y?x-y+1:1); P(","); }
    if (!e->certified) { P("\"R\":"); N(q->R); P(",\"T\":"); N(q->T); P(","); }
    P("\"a\":"); N(x); P(",\"alpha\":"); N(x+y); P(",\"b\":"); N(y);
    if (p->op==DIVMOD) {
        P(",\"divisor_classification\":{\"classification\":"); S(q->row==A4_ZERO_DIVISOR?"zero":"positive");
        P(",\"method\":"); S(y==1?"zero-mark":"validated-width"); P(",\"reference\":"); ref(l,e->y); P("}");
    }
    if (!e->certified) { P(",\"gamma\":"); N(q->gamma); P(",\"p\":"); N(q->p); }
    P(",\"route\":"); row_name(l,e,p); P("},");
    if (e->beyond) P("\"header_size\":{\"basis\":\"headers\",\"construction\":1,\"size_pass\":\"unreached\"},");
}
/* What is left of an allowance, and one more. */
static void remaining_and_one(line *l,run *r,const char *s,size_t spent) {
    if (spent) { remaining(l,r,s,spent-1); return; }
    size_t length=strlen(s);
    char *t=malloc(length+2);
    if (!t) { l->failed=true; return; }
    t[0]='0'; memcpy(t+1,s,length+1);
    size_t i=length;
    while (t[i]=='9') t[i--]='0'; /* t[0] is no 9 */
    ++t[i];
    put(l,t+(t[0]=='0')); free(t);
}
/* An end of a set of widths. At a certified stop it is 2^power+plus-minus and is not worked out. In the image of the set under s -> max(0,s-C), what
   is left of C goes into `minus`, and an end that C covers is 0. */
static void end(line *l,run *r,const event *e,bool high,bool image) {
    size_t n=image?(high?e->short_hi:e->short_lo):(high?e->u.hi:e->u.lo);
    if (!e->certified || (image && !n)) { N(n); return; }
    P("{\"minus\":");
    if (!image) N(high);
    else if (high) remaining_and_one(l,r,r->o->construction,r->spent.c);
    else remaining(l,r,r->o->construction,r->spent.c);
    P(",\"plus\":"); N(e->u.a); P(",\"power\":"); N(high?e->u.b:e->u.b-1); P("}");
}
static void widths(line *l,run *r,const event *e,bool image) {
    if (e->u.form==A4_PAIR) { domain(l,false,image?e->short_lo:e->u.lo,image?e->short_hi:e->u.hi); return; }
    P("{\"kind\":\"interval\",\"lower\":"); end(l,r,e,false,image);
    P(",\"upper\":"); end(l,r,e,true,image); P("}");
}
static void symbolic(line *l,run *r,const event *e,const node *p,bool work) {
    static const char *const results[]={"bits(left*right)","3+bits(quotient)+bits(remainder)","bits(left<<right)","bits(left>>right)","bits(left&right)","bits(left|right)",
        "bits(left^right)"};
    P("{\""); P(work?"W":"C"); P("\":"); remaining(l,r,work?r->o->work:r->o->construction,work?r->spent.w:r->spent.c);
    P(",\"definition\":"); S(p->definition); P(",\"expression\":\"");
    if (work) P("a+b+R+T+gamma-W");
    else { P("max(0,"); P(results[A4_OP(p->op)]); P("-C)"); }
    P("\",\"occurrence\":"); S(p->occ); P(",\"operands\":["); ref(l,e->x); P(","); ref(l,e->y);
    P("],\"price_row\":"); row_name(l,e,p); P(",\"profile\":"); S(r->o->profile);
    P(",\"site\":"); S(p->site); P(",\"visit\":"); N(r->im->visits[e->i]); P("}");
}
static void row_evidence(line *l,run *r,const event *e,const node *p) {
    P(",\"size_pass\":\"unreached\",\"width_evidence\":{\"classification\":");
    S(!e->short_hi?"sufficient":e->short_lo?"short":"undetermined");
    P(",\"deficit_image\":"); widths(l,r,e,true);
    P(",\"exact_deficit\":"); if (e->unknown_d) P("null"); else N(e->deficit.c);
    P(",\"exact_width\":"); if (e->unknown_c) P("null"); else N(e->request.c);
    P(",\"minimum\":"); end(l,r,e,false,true);
    P(",\"possible_widths\":"); widths(l,r,e,false);
    P(",\"symbolic_deficit\":"); symbolic(l,r,e,p,false); P("}");
    if (!e->certified) return;
    P(",\"work_certificate\":{\"available\":"); remaining(l,r,r->o->work,r->spent.w); P(",\"power\":"); N(e->u.b-1); P(",\"row\":"); row_name(l,e,p);
    P(",\"symbolic_deficit\":"); symbolic(l,r,e,p,true); P(",\"width\":"); N(e->u.b); P("}");
}
static void part_widths(line *l,const event *e) { P(",\"widths\":{\"quotient\":"); N(e->wide[0]); P(",\"remainder\":"); N(e->wide[1]); P("}"); }
/* The pair of a division. By zero it is the standing zero and the dividend itself, and no digit is read. */
static void division_publication(line *l,const event *e,bool stage) {
    static const char *const roles[]={"quotient","remainder"},*const sources[]={"descriptor-canonical-zero","obtained-dividend"};
    const block *b=e->box;
    bool zero=e->u.row==A4_ZERO_DIVISOR;
    P("{\"construction\":"); N(e->request.c); P(",");
    if (!zero) { digit_ranges(l,e,1); P(","); }
    P("\"header\":{\"arity\":2,\"kind\":\"tuple\"}");
    if (!zero) {
        P(",\"natural_stages\":[");
        for (size_t j=0;j<2;++j) {
            const block *n=b->slot[j];
            P(j?",{\"binary_digits\":\"":"{\"binary_digits\":\"");
            for (size_t i=n->width;i--;) P(((n->n.limbs[i/32]>>(i%32))&1u)?"1":"0");
            P("\",\"natural\":"); natural(l,&n->n); P(",\"reference\":"); ref(l,n); P(",\"role\":"); S(roles[j]);
            P(",\"width\":"); N(n->width); P("}");
        }
        P("]");
    }
    if (stage) P(",\"phase\":\"Stage\"");
    P(",\"reference\":"); ref(l,b);
    if (zero) {
        P(",\"slot_origins\":[");
        for (size_t j=0;j<2;++j) { P(j?",{\"reference\":":"{\"reference\":"); ref(l,b->slot[j]); P(",\"source\":"); S(sources[j]); P("}"); }
        P("]");
    }
    P(",\"slots\":["); ref(l,b->slot[0]); P(","); ref(l,b->slot[1]); P("]");
    if (!zero) part_widths(l,e);
    P("}");
}
/* Zero shifted left. No digit is read, and the 0 is a formed one. */
static void zero_publication(line *l,const event *e,bool stage) {
    P("{\"binary_digits\":\"0\","); digit_ranges(l,e,1); P(",\"natural\":0,"); if (stage) P("\"phase\":\"Stage\",");
    P("\"reference\":"); ref(l,e->box); P(",\"width\":1}");
}
/* The member `primitive`. Only a commit names the row; add and sub name theirs also at a scheduled stop under the full hold. */
static void row_primitive(line *l,const event *e,const node *p,bool ok) {
    P(",\"primitive\":{\"position_check\":\"unreached\",\"result_source\":");
    if (!ok) { P("\"unreached\",\"route\":\"unreached\"}"); return; }
    P("{\"kind\":"); S(e->route==WRONG_KIND?"admitted-none":p->op==DIVMOD?"formed-tuple":p->op==MUL?"constructed-product":p->op==SHL || p->op==SHR?"constructed-shift":"constructed-bits");
    P(",\"reference\":"); ref(l,e->box); P("},\"route\":"); row_name(l,e,p); P("}");
}
#else
_Static_assert(A4_OP(MUL)==A4_MUL && A4_OP(DIVMOD)==A4_DIVMOD && A4_OP(SHL)==A4_SHL && A4_OP(SHR)==A4_SHR && A4_OP(AND)==A4_AND && A4_OP(OR)==A4_OR && A4_OP(XOR)==A4_XOR,"the order of the operations");
/* bits(n-less), or 0 if n is below `less`. Nothing is stored: the words of the difference go by from the lowest up. */
static size_t width_left(const m1_nat *n,size_t less) {
    size_t top=0;
    uint32_t high=0;
    uint64_t borrow=0;
    for (size_t i=0;i<n->count;++i) {
        uint64_t take=(i<2?(uint32_t)(less>>(32*i)):0)+borrow; /* at most 2^32, and then the borrow comes back and the word stays */
        uint32_t v=(uint32_t)(n->limbs[i]-take);
        borrow=n->limbs[i]<take;
        if (v) { top=i; high=v; }
    }
    return borrow || (n->count==1 && less>>32)?0:32*top+bits(high);
}
/* Is 2^power+a-minus over what is left of C? With k = C-spent-a+minus the question is whether 2^power > k, which the width of k tells. A stop is
   certified for b >= 3 only, so power >= 2, and a k of 0 or below is no other case. */
static bool over(const run *r,size_t power,size_t a,size_t minus) { return width_left(&r->construction,r->spent.c+a-minus)<=power; }
/* The work is refused. What the two headers leave open of the construction, and what of it C would not cover. If only one number is possible, the
   request and the deficit say it. */
static void refuse_work(const run *r,event *e) {
    const a4_quote *q=&e->u;
    const char *c=r->o->construction;
    e->state=WORK;
    if (e->certified) { e->short_lo=over(r,q->b-1,q->a,0); e->short_hi=over(r,q->b,q->a,1); } /* only whether they are 0 */
    else { e->short_lo=a1_short(c,r->spent.c+q->lo); e->short_hi=a1_short(c,r->spent.c+q->hi); }
    e->unknown_c=e->certified || q->lo!=q->hi;
    e->request.c=e->unknown_c?0:q->lo;
    e->unknown_d=e->short_lo!=e->short_hi || (e->certified && e->short_lo);
    e->deficit.c=e->unknown_d?0:e->short_lo;
}
/* Under the full hold, all the room of a division before its first digit: the quotient, the remainder and the pair, whose slots borrow the two. If one
   is missing, the event has what there is, and event_step gives it back. A division by zero makes the pair alone, over the standing zero and x. */
static bool part_room(run *r,event *e,block *x) {
    if (e->u.row!=A4_ZERO_DIVISOR)
        for (size_t j=0;j<2;++j) {
            block *n=e->part[j]=allocate_block(0);
            if (!n || !a1_reserve(&n->n,e->wide[j])) return false;
            n->width=e->wide[j];
            n->id=(name){NULL,r->formed+1+j};
        }
    block *b=e->box=allocate_block(2);
    if (!b) return false;
    b->kind=A1_TUPLE; b->width=1;
    b->slot[0]=e->part[0]?e->part[0]:r->standing;
    b->slot[1]=e->part[1]?e->part[1]:x;
    b->id=(name){NULL,r->formed+(e->part[0]?3:1)};
    e->divided=true;
    return true;
}
/* What `reckon` does after the quote. The two early divisions have both checks behind them, and any other row holds its work. The order is that of `arith`:
   a pass that finds the width and stores nothing but scratch, the construction, the line of a possible stop, the room, the digits. The scratch is lent for both
   passes of a product or a division, which leaves the digits of the result there, and this function neither keeps it nor gives it back. */
static bool stage(run *r,activation *f,event *e,a4_op op,uint32_t *scratch) {
    block *x=e->x,*y=e->y;
    const a4_quote *q=&e->u;
    if (q->c) {
        e->wide[0]=1; e->wide[1]=x->width; /* of a short division. A shifted zero has no use for them */
    } else {
        size_t width;
        if (op==A4_MUL) width=nat_size_mul(&x->n,&y->n,q,scratch,e);
        else if (op==A4_SHL) width=(e->shift=nat_size_shl(&x->n,&y->n,q,e)).width;
        else if (op==A4_SHR) width=(e->shift=nat_size_shr(&y->n,q,e)).width;
        else if (op==A4_DIVMOD) { nat_size_divmod(&x->n,&y->n,q,scratch,e,e->wide,e->wide+1); width=3+e->wide[0]+e->wide[1]; }
        else width=nat_size_bits(op,&x->n,&y->n,q,e);
        e->request.c=width;
        e->deficit.c=a1_short(r->o->construction,r->spent.c+width);
        if (e->deficit.c) { e->state=CONSTRUCTION; return true; }
    }
    if (!prepare_stop(r,f,e)) return false;
    if (STOPPED(e)) return true;
    size_t width=e->request.c;
    if (!a4_printable(width)) return A1_LIMITED(r,e->i,RECORD,"record bytes"); /* before any room is taken for it */
    e->emitting=1;
    if (op==A4_DIVMOD) {
        if (!part_room(r,e,x)) { e->state=HOST; return true; }
        return !e->part[0] || nat_divmod(q->row,&e->part[0]->n,&e->part[1]->n,&x->n,&y->n,scratch,e) || fail(r,"digit fill");
    }
    block *b=e->box=allocate_block(0);
    if (!b || !a1_reserve(&b->n,width)) { e->state=HOST; return true; }
    bool made=q->row==A4_ZERO_SHIFTED?true: /* what a1_reserve gives is 0 */
              op==A4_MUL?nat_mul(&b->n,&x->n,&y->n,scratch):op==A4_SHL?nat_shl(&b->n,&x->n,&e->shift,e):op==A4_SHR?nat_shr(&b->n,&x->n,&e->shift,e):
              nat_bits(op,&b->n,&x->n,&y->n,width,e);
    if (!made || m1_nat_width(&b->n,&b->width)!=NAT_OK || b->width!=width) return fail(r,"digit fill");
    b->id=(name){NULL,r->formed+1};
    return true;
}
/* An event of table E4-b. The quote takes the widths from the headers, for a division also whether the divisor is zero, and for a left shift whether x
   is, and the width of the work that is left. A price or a result that this build can't hold is no cut. The run is then incomplete and says which limit it met. */
static bool reckon(run *r,activation *f,event *e) {
    const node *s=r->im->nodes+e->i;
    size_t at=r->im->nodes[s->args[0]].dest;
    const ticket *t=owner(r,f,f->cells+at,at,"read");
    if (!t) return false;
    at=r->im->nodes[s->args[1]].dest;
    const ticket *v=owner(r,f,f->cells+at,at,"read");
    if (!v) return false;
    const block *x=e->x=t->box,*y=e->y=v->box;
    if (!r->none) return fail(r,"an operation of E4 in a profile without none");
    if (x->width>=SIZE_MAX-y->width) return A1_LIMITED(r,e->i,QUOTE,"quote capacity");
    if (x->kind!=A1_NATURAL || y->kind!=A1_NATURAL) return retain_none(r,f,e,x->width+y->width+1);
    const a4_op op=A4_OP(s->op);
    const a4_quote *q=&e->u;
    a4_quoted quoted=a4_price(op,x->width,y->width,op==A4_DIVMOD?m1_nat_zero(&y->n):op==A4_SHL && m1_nat_zero(&x->n),op==A4_SHL?width_left(&r->work,r->spent.w):0,&e->u);
    if (quoted==A4_CAPACITY) return A1_LIMITED(r,e->i,QUOTE,"quote capacity");
    e->route=q->c?PARTED:ARITHMETIC;
    e->certified=quoted==A4_CERTIFIED;
    e->beyond=op==A4_SHR && y->width>bits(x->width);
    if (q->w>SIZE_MAX-r->spent.w || (e->certified?q->a:q->c?q->c:q->hi)>SIZE_MAX-r->spent.c) return A1_LIMITED(r,e->i,ACCOUNT,"account capacity");
    e->request.w=q->w;
    e->deficit.w=a1_short(r->o->work,r->spent.w+q->w);
    if (q->c) {
        e->request.c=q->c;
        e->deficit.c=a1_short(r->o->construction,r->spent.c+q->c);
        if (e->deficit.w || e->deficit.c) { e->state=e->deficit.w?WORK:CONSTRUCTION; return true; }
    } else if (e->certified || e->deficit.w) { refuse_work(r,e); return true; }
    if ((op!=A4_DIVMOD && op!=A4_MUL) || q->c) return stage(r,f,e,op,NULL);
    /* The work is held, and the digits that the size pass keeps are paid in T. Nothing in the record can say yet that there was no room for
       them, since the line of a stop needs the full pair. So the run ends as one that this tool did not complete, after the last line that it sent, as
       it does when the digits of a sum find no room in the editions before (E4-e, "No room for the workspace"). */
    uint32_t *scratch=calloc(x->n.count+(op==A4_MUL?y->n.count:1),sizeof *scratch);
    if (!scratch) return A1_LIMITED(r,e->i,DIGITS,"digit buffer");
    bool on=stage(r,f,e,op,scratch);
    free(scratch);
    return on;
}
#endif
