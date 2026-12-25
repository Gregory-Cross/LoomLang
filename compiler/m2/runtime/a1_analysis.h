/* What E3 adds for an analysis (S3 B01, B02, B04, B07, B13). a1_records.c includes the first two parts for the spelling, a1_runtime.c the
   third. All are in images of E3 only.
   An analysis has no price and no event. It sends one line before its subject starts and one when the subject has its value, or, if the run
   is cut in the subject, one after the stop line. */
#ifdef A1_ANALYSIS_PRINTER
static void subject_header(line *l,const run *r,const block *b) {
    if (b->kind==A1_CASE) case_header(l,r,b);
    else if (b->kind==A1_TUPLE) { P("{\"arity\":"); N(b->arity); P(",\"kind\":\"tuple\"}"); }
    else P("{\"kind\":\"natural\"}");
}
static void place(line *l,const node *p) { P("{"); loc(l,p); P("}"); }
/* One line of an analysis. `q` is the open subject, as it was entered. Of a selection, `t` is the subject's ticket, `k` the path that was
   taken and `next` the ticket that the variable of an arm or a bare none will have. Of a cut, `stop` is the line that said why the run ended,
   and its member `stop` is written here again, byte for byte. */
static bool subject_line(run *r,const activation *f,const open_subject *q,const char *transition,const ticket *t,size_t k,const ticket *next,
                         const line *stop,unsigned kind) {
    A1_NO_LINE(true);
    const m1_offer *o=r->o;
    const node *s=r->im->nodes+q->site;
    const m1_choice *c=r->im->choices+s->choice;
    bool arm=next && k<s->alternative;
    line out={0},*l=&out;
    (void)kind;
    out.limit=A1_RECORD_BYTES; out.at_limit="record bytes";
    A4_LINE(r,l,q->site,q->visit);
    A1_WATCH(l,r,kind);
    P("{");
    if (t) {
        P("\"accesses\":[{\"access\":\"subject-header\",\"phase\":\"AnalysisSelection\",\"reference\":"); ref(l,t->box); P("}");
        if (arm) {
            P(",{\"access\":\"payload-reference\",\"obtained_reference\":"); ref(l,next->box);
            P(",\"phase\":\"AnalysisSelection\",\"reference\":"); ref(l,t->box); P("}");
        }
        P("],");
    }
    P("\"activation\":"); N(q->number); P(",\"available\":"); available(l,r,r->spent); P(",\"batch\":"); S(o->batch);
    P(",\"choice\":["); S(c->name); P(","); P(c->count); P("],\"committed_prefix\":"); N(r->prefix);
    P(",\"definition\":"); S(s->definition); P(",\"kind\":\"private-structure\",\"observer\":"); S(o->observer);
    P(",\"occurrence\":"); S(s->occ);
    if (t) {
        P(",\"selection\":{");
        if (arm) { P("\"binding\":{"); binding(l,r,f,q->site,k,next); P("},"); }
        if (arm || !next) { P("\"body\":"); place(l,r->im->nodes+s->args[k+1]); P(","); }
        P("\"kind\":"); S(arm?"branch":next?"Q-CaseNone":"else");
        if (arm) { P(",\"position\":"); N(k); }
        else if (next) { P(",\"reference\":"); ref(l,next->box); }
        P("}");
    }
    P(",\"site\":"); S(s->site); P(",\"start\":"); S(o->start); P(",\"start_context\":"); context(l,r);
    if (stop) { P(","); append(l,stop->data+stop->from,stop->to-stop->from); }
    if (t) {
        P(",\"subject_header\":"); subject_header(l,r,t->box);
        P(",\"subject_origin\":"); origin(l,r,f,A1_SOURCE(t));
    }
    P(",\"subject_prefix_before\":"); N(q->prefix);
    if (t) { P(",\"subject_reference\":"); ref(l,t->box); }
    P(",\"subject_site\":"); place(l,r->im->nodes+s->args[0]); P(",\"transition\":"); S(transition); P(",\"visit\":"); N(q->visit); P("}");
    return finish_line(r,l,"record storage");
}
bool a1_entered(run *r,const activation *f,const open_subject *q) { return subject_line(r,f,q,"analysis-enter",NULL,0,NULL,NULL,13); }
bool a1_selected(run *r,const activation *f,const open_subject *q,const ticket *t,size_t k,const ticket *next) {
    return subject_line(r,f,q,"analysis-select",t,k,next,NULL,14);
}
/* The run ended inside these subjects. Each says so, the innermost first, until a line can't be stored or sent. */
void a1_cut(run *r,const activation *f,const line *stop) {
    for (size_t n=r->open;n-- && subject_line(r,f,r->im->subjects+n,"analysis-subject-cut",NULL,0,NULL,stop,15);) {}
}
#elif defined A1_ORIGIN_PRINTER
/* Where a value came from. A producer without an ordinal is no payment, but the analysis that gave none by itself. */
static void origin(line *l,run *r,const activation *f,producer p) {
    const node *s=r->im->nodes+p.site;
    if (p.ordinal) { paid(l,r,f,p.site,p.ordinal,p.visit); return; }
    P("{\"activation\":"); N(f->number); P(",\"definition\":"); S(s->definition); P(",\"occurrence\":"); S(s->occ);
    P(",\"origin\":\"Q-CaseNone\",\"site\":"); S(s->site); P(",\"visit\":"); N(p.visit); P("}");
}
/* The one member that says it for a value in a list or at a let. */
static void supplier(line *l,run *r,const activation *f,const ticket *t,const char *whose) {
    P("\""); P(whose); P(t->origin.site?"origin\":":"paid_event\":"); origin(l,r,f,A1_SOURCE(t));
}
static void completed(line *,run *,const activation *,size_t,size_t,bool);
/* An argument with its ticket, and the activation in which it was paid. A bare none shows its origin and the payment that stands for it. */
static void supplied(line *l,run *r,const activation *f,const ticket *t,size_t pos) {
    P("{"); supplier(l,r,f,t,"");
    if (t->origin.site) { P(",\"paid_event\":"); paid(l,r,f,t->site,t->ordinal,t->visit); }
    P(",\"position\":"); N(pos); P(",\"reference\":"); ref(l,t->box); P("}");
}
/* An argument at the quote of its call, after the call's check. */
static void prepaid(line *l,run *r,const activation *f,size_t i,size_t pos) {
    const ticket *t=r->im->tickets+destination(r,f,i)->index;
    if (t->origin.site) supplied(l,r,f,t,pos); else completed(l,r,f,i,pos,false);
}
/* What arm k knows of its variable: in the line of the selection, and again in every read of it. The braces are the caller's. The subject may
   be gone when the variable is read, so its name and its origin stand in the variable's own ticket. */
static void binding(line *l,run *r,const activation *f,size_t site,size_t k,const ticket *t) {
    const node *s=r->im->nodes+site;
    const block subject={.id=t->subject};
    P("\"activation\":"); N(f->number); P(",\"analysis_site\":{"); loc(l,s); P("},\"analysis_visit\":"); N(t->visit);
    P(",\"binder\":"); S(s->arms[k].name); P(",\"bound_at_prefix\":"); N(t->bound); P(",\"branch_position\":"); N(k);
    P(",\"reference\":"); ref(l,t->box); P(",\"subject_origin\":"); origin(l,r,f,t->origin); P(",\"subject_reference\":"); ref(l,&subject);
}
/* The source of a local that reads the variable of an arm. False: it reads something else. The arms can share a cell, so the arm is found by
   the place of the read: it is the child of the analysis in which the read stands. */
static bool arm_source(line *l,run *r,const activation *f,const node *p) {
    const node *s=r->im->nodes+p->binder_site,*in=p;
    if (s->op!=ANALYSIS) return false;
    while (in->parent && in->parent!=p->binder_site) in=r->im->nodes+in->parent;
    size_t k=in->position-2; /* the subject has position 1 and is no arm: then k is past every arm */
    if (!in->parent || k>=s->alternative || s->arms[k].cell!=p->binding) refuse(l,r,"record binder");
    else binding(l,r,f,p->binder_site,k,r->im->tickets+f->cells[p->binding].index);
    return true;
}
#else
/* The subject of analysis i starts. Its visit counts from here, whatever comes of it. */
bool a1_enter(run *r,activation *f,size_t i) {
    uint64_t *v=r->im->visits+FIRST(r->im,i); /* the copies of a shared operand are one site */
    if (r->open==r->im->subject_count) return fail(r,"open subject table");
    if (*v==A1_LIMIT) return fail(r,"analysis visit");
    ++*v;
    open_subject *q=r->im->subjects+r->open;
    *q=(open_subject){i,f->number,*v,r->prefix};
    if (!a1_entered(r,f,q)) return false; /* without its line the subject never starts */
    ++r->open;
    return true;
}
/* The subject has its value. Which path runs now? The answer is its number, or the number after the last path if the value is no case of this
   choice: then this step itself puts the admitted none into the cell where the paths meet. -1 is a stop.
   Everything that can fail is tested before the line, and the line is sent before an owner changes. Then the new owner comes first and the
   release of the subject after it, since the subject may be the only holder of its payload. */
int a1_select(run *r,activation *f,size_t i) {
    const image *im=r->im;
    const node *s=im->nodes+i;
    size_t from=im->nodes[s->args[0]].dest,paths=s->arity-1,k=paths,to=s->dest,at=r->low;
    const open_subject *q=r->open?im->subjects+r->open-1:NULL;
    if (!q || q->site!=i || q->number!=f->number) { fail(r,"open subject"); return -1; }
    const ticket *t=owner(r,f,f->cells+from,from,"select");
    if (!t) return -1;
    const block *b=t->box;
    block *kept=r->none;
    if (b->kind==A1_CASE && b->tag.choice==s->choice) {
        for (k=0;k<s->alternative && s->arms[k].number!=b->tag.number;) ++k;
        if (k==paths) { fail(r,"an analysis without a path for this case"); return -1; }
        kept=NULL;
        if (k<s->alternative) {
            if (!a1_live_slot(r,b,0,"select")) return -1;
            kept=b->slot[0]; to=s->arms[k].cell;
        }
    } else if (!kept) { fail(r,"an analysis in a profile without none"); return -1; }
    ticket next={0};
    if (kept) {
        if (!live(kept)) { fail_holder(r,kept,"pool","select"); return -1; }
        if (kept->refs==SIZE_MAX) { fail(r,"retain overflow"); return -1; }
        if (f->cells[to].box) { fail(r,a1_cell_full(f->call,to)); return -1; }
        while (at<im->capacity && im->tickets[at].box) ++at;
        if (at==im->capacity) { fail(r,"ticket table"); return -1; }
        next=(ticket){.box=kept,.holder=f->cells+to,.activation=f->number,.gen=im->tickets[at].gen};
        if (k==paths) { /* none is a value, paid for as the subject was. Its origin says that no event made it */
            next.site=t->site; next.visit=t->visit; next.ordinal=t->ordinal;
            next.origin=(producer){i,q->visit,0};
        } else { /* a variable: without a payment, so without an ordinal */
            next.site=i; next.visit=q->visit; next.bound=r->prefix;
            next.origin=A1_SOURCE(t); next.subject=b->id;
        }
    }
    if (!a1_selected(r,f,q,t,k,kept?&next:NULL)) return -1;
    --r->open;
    if (kept) {
        im->tickets[at]=next;
        f->cells[to]=(cell){kept,at,next.gen};
        ++kept->refs; live_acquire();
    }
    return a1_release(r,f,from,false)?(int)k:-1;
}
/* Cell 0 is the entry's or a called definition's first parameter. Only a definition without parameters, which nothing can call, has a variable there. */
static bool first_cell_taken(const image *im,const char *definition) {
    if (!strcmp(definition,im->definition)) return true;
    for (size_t i=1;i<im->count;++i)
        if (im->nodes[i].op==CALL && !strcmp(im->nodes[i].callee,definition)) return true;
    return false;
}
/* An analysis names a row of the image's table of choices, and each arm one of its alternatives and a cell. It has a subject and at most one
   path after the arms. No other site has arms. */
static bool valid_analysis(const image *im,const node *p) {
    char number[3*sizeof(size_t)+1];
    if (p->op!=ANALYSIS) return !p->arms;
    if (p->choice>=im->choice_count || p->arity<p->alternative+1 || p->arity>p->alternative+2 || !p->arms!=!p->alternative) return false;
    for (size_t k=0;k<p->alternative;++k) {
        snprintf(number,sizeof number,"%zu",p->arms[k].number);
        if (by_length(number,im->choices[p->choice].count)>=0 || !p->arms[k].name || (!p->arms[k].cell && first_cell_taken(im,p->definition))) return false;
    }
    return true;
}
#endif
