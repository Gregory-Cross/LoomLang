/* What E3 adds for a definition by rules (S3 B03 to B05, B10, B13). a1_records.c includes the first two parts for the spelling, a1_runtime.c
   the third. All are in images of E3 only.
   A paid call starts the search in the new activation, and so does every turn of a jump: the heads in written order, each from its first
   parameter to its last. The search has no price and no event. It sends one line, or, if there was no work for the call, one after the stop
   line that says that no head was tried. */
#ifdef A1_RULE_PRINTER
/* One access, if there is a line for it. After the first in a list comes a comma. */
static void look(line *l,const run *r,const char *access,const block *b,const block *slot,size_t position,size_t depth) {
    if (!l) return;
    if (l->length && l->data[l->length-1]!='[') P(",");
    P("{\"access\":"); S(access);
    if (slot) { P(",\"obtained_reference\":"); ref(l,slot); }
    else { P(",\"header\":"); subject_header(l,r,b); }
    P(",\"parameter_position\":"); N(position); P(",\"payload_depth\":"); N(depth); P(",\"phase\":\"RuleSelection\",\"reference\":"); ref(l,b); P("}");
}
/* Does this argument fit the pattern? The search and its line both ask here, so they can't differ. `*at` goes from the argument inward, and
   ends at the block that a variable names, or at the one that didn't fit, `*depth` payloads below the argument. The kind and the whole tag
   come before the slot. The parameter owns the argument, and so all that is met on the way. */
fit a1_fits(run *r,const pattern *p,size_t position,block **at,size_t *depth,line *l) {
    for (*depth=0;*depth<p->depth;++*depth) {
        const struct case_tag *asked=p->tags+*depth;
        const block *b=*at;
        look(l,r,"pattern-header",b,NULL,position,*depth);
        if (b->kind!=A1_CASE) return NO_CASE;
        if (b->tag.choice!=asked->choice || b->tag.number!=asked->number) return OTHER_TAG;
        if (!a1_live_slot(r,b,0,"match")) return BROKEN;
        *at=b->slot[0];
        look(l,r,"pattern-payload-reference",b,*at,position,*depth);
    }
    if (p->name) return FITS;
    look(l,r,"empty-payload-header",*at,NULL,position,*depth);
    return (*at)->kind==A1_TUPLE && !(*at)->arity?FITS:NOT_EMPTY;
}
static void whole_tag(line *l,const run *r,struct case_tag t) {
    P("["); S(r->im->choices[t.choice].name); P(","); P(r->im->choices[t.choice].count); P(","); N(t.number); P("]");
}
/* The variables that the first n places of a head bind. */
static void bindings(line *l,run *r,const activation *f,const node *s,size_t k,size_t n) {
    bool comma=false;
    for (size_t j=0;j<n;++j) {
        const pattern *p=s->heads+k*s->choice+j;
        block *b=f->cells[j].box;
        size_t depth;
        if (!p->name || a1_fits(r,p,j+1,&b,&depth,NULL)!=FITS) continue;
        P(comma?",{":"{"); rule_binding(l,r,f,s,k,j,b); P("}");
        comma=true;
    }
}
/* All that rule k shows: its accesses, and then what it binds, or where it fails and what it had bound before. */
static void tried(line *l,run *r,const activation *f,const node *s,size_t k) {
    const pattern *head=s->heads+k*s->choice;
    block *at=NULL;
    size_t j=0,depth=0;
    fit found=FITS;
    P("{\"accesses\":[");
    for (;j<s->choice;++j) {
        at=f->cells[j].box;
        if ((found=a1_fits(r,head+j,j+1,&at,&depth,l))!=FITS) break;
    }
    if (found==BROKEN) { l->failed=true; return; }
    if (found==FITS) { P("],\"body\":"); place(l,r->im->nodes+s->args[k]); }
    else {
        P("],\"discarded_bindings\":["); bindings(l,r,f,s,k,j); P("],\"failing_position\":"); N(j+1); P(",\"failure\":{");
        if (found==OTHER_TAG) { P("\"expected\":"); whole_tag(l,r,head[j].tags[depth]); P(",\"observed\":"); whole_tag(l,r,at->tag); P(","); }
        P("\"payload_depth\":"); N(depth); P(",\"reason\":"); S(found==OTHER_TAG?"different-tag":found==NO_CASE?"non-case":"non-empty-payload"); P("}");
    }
    P(",\"rule\":"); N(k);
    if (found==FITS) { P(",\"substitution\":["); bindings(l,r,f,s,k,s->choice); P("]"); }
    P("}");
}
/* The line of call i, whose arguments `caller` paid. `s` is the node of the rules and k the one that was found, in the activation f. Without
   `s` the call was refused: the arguments are still the caller's, and there is no activation. */
static bool search_line(run *r,const activation *caller,const activation *f,size_t i,const node *s,size_t k,unsigned kind) {
    A1_NO_LINE(true);
    const m1_offer *o=r->o;
    const node *p=r->im->nodes+i;
    line out={0},*l=&out;
    (void)kind;
    out.limit=A1_RECORD_BYTES; out.at_limit="record bytes";
    A4_LINE(r,l,i,r->im->visits[i]);
    A1_WATCH(l,r,kind);
    P("{\"activation\":"); N(caller->number); P(",\"available\":"); available(l,r,r->spent); P(",\"batch\":"); S(o->batch);
    if (s) { P(",\"call_commit_ordinal\":"); N(f->bound); P(",\"callee_activation\":"); N(f->number); }
    P(",\"committed_prefix\":"); N(r->prefix); P(",\"definition\":"); S(p->definition); P(",\"kind\":\"private-structure\",\"observer\":"); S(o->observer);
    P(",\"occurrence\":"); S(p->occ); P(",\"phase\":"); S(s?"RuleSelection":"WorkCheck"); P(",\"ready_arguments\":[");
    for (size_t j=0;j<p->arity;++j) {
        if (j) P(",");
        if (s) supplied(l,r,caller,r->im->tickets+f->cells[j].index,j+1); else prepaid(l,r,caller,p->args[j],j+1);
    }
    P("]");
    if (s) {
        P(",\"rejected\":[");
        for (size_t n=0;n<k && !l->failed;++n) { if (n) P(","); tried(l,r,f,s,n); }
        P("],\"selected\":"); tried(l,r,f,s,k);
    }
    P(",\"selection\":"); S(s?"matched":"unreached"); P(",\"site\":"); S(p->site); P(",\"start\":"); S(o->start);
    P(",\"start_context\":"); context(l,r); P(",\"target\":"); S(p->callee); P(",\"transition\":\"rule-selection\",\"visit\":"); N(r->im->visits[i]); P("}");
    return finish_line(r,l,"record storage");
}
bool a1_matched(run *r,const activation *f,size_t i,size_t k) {
    const activation caller={.number=r->im->tickets[f->cells[0].index].payer};
    return search_line(r,&caller,f,r->called,r->im->nodes+i,k,16);
}
bool a1_unreached(run *r,const activation *f,size_t i) { return search_line(r,f,NULL,i,NULL,0,17); }
#elif defined A1_RULE_BINDER
/* What rule k knows of the variable in place j of its head: in the line of the search, and again in every read of it. The braces are the
   caller's. The parameter keeps the argument for as long as the variable lives, so its ticket tells what the argument was and who paid it. */
static void rule_binding(line *l,run *r,const activation *f,const node *s,size_t k,size_t j,const block *b) {
    const pattern *p=s->heads+k*s->choice+j;
    const ticket *t=r->im->tickets+f->cells[j].index;
    const activation payer={.number=t->payer};
    P("\"activation\":"); N(f->number);
    if (t->origin.site) { P(",\"argument_origin\":"); origin(l,r,&payer,t->origin); }
    P(",\"argument_paid_event\":"); paid(l,r,&payer,t->site,t->ordinal,t->visit); P(",\"argument_reference\":"); ref(l,t->box);
    P(",\"binder\":"); S(p->name); P(",\"bound_at_prefix\":"); N(f->bound); P(",\"parameter_position\":"); N(j+1);
    P(",\"payload_depth\":"); N(p->depth); P(",\"reference\":"); ref(l,b); P(",\"rule\":"); N(k);
}
/* The source of a local that reads a variable of a head. False: it reads something else. The rules share cells, so the place of the read
   tells the rule, and the cell tells which place of the head. */
static bool rule_source(line *l,run *r,const activation *f,const node *p) {
    const node *s=r->im->nodes+p->binder_site,*in=p;
    if (s->op!=RULES) return false;
    while (in->parent && in->parent!=p->binder_site) in=r->im->nodes+in->parent;
    size_t j=0;
    const pattern *head=in->parent?s->heads+(in->position-1)*s->choice:NULL;
    while (head && j<s->choice && (!head[j].name || head[j].cell!=p->binding)) ++j;
    if (!head || j==s->choice || !f->cells[j].box) refuse(l,r,"record binder");
    else rule_binding(l,r,f,s,in->position-1,j,f->cells[p->binding].box);
    return true;
}
#else
/* Has this definition rules? */
static bool ruled(const run *r,const char *definition) {
    for (size_t n=0;n<r->im->ruled_count;++n)
        if (!strcmp(r->im->nodes[r->im->ruled[n]].definition,definition)) return true;
    return false;
}
/* Which rule does this activation take? The answer is its number, and -1 is a stop. Everything that can fail is tested before the line, and
   the line is sent before a count changes. Then every variable of the head becomes an owner of its own, in the order of the parameters, also
   if two of them name one block, or one a block inside the other's. The arguments keep their owners. */
int a1_match(run *r,activation *f,size_t i) {
    const image *im=r->im;
    const node *s=im->nodes+i;
    const pattern *head=s->heads;
    size_t n=s->choice,k=0,j,at=r->low,depth,wanted=0;
    block *b;
    if (f->bound!=r->prefix) { fail(r,"a search of rules away from its call"); return -1; }
    for (j=0;j<n;++j) {
        const ticket *t=owner(r,f,f->cells+j,j,"match");
        if (!t) return -1;
        if (!t->assigned || !t->payer) { argument_fault(r,j,"without its call"); return -1; }
    }
    for (;k<s->alternative;++k,head+=n) {
        for (j=0;j<n;++j) {
            b=f->cells[j].box;
            fit found=a1_fits(r,head+j,j+1,&b,&depth,NULL);
            if (found==BROKEN) return -1;
            if (found!=FITS) break;
        }
        if (j==n) break;
    }
    if (k==s->alternative) { fail(r,"a call that no rule matches"); return -1; }
    for (j=0;j<n;++j) wanted+=head[j].name!=NULL;
    for (j=0;j<n;++j) {
        if (!head[j].name) continue;
        b=f->cells[j].box;
        if (a1_fits(r,head+j,j+1,&b,&depth,NULL)!=FITS) return -1;
        if (b->refs>SIZE_MAX-wanted) { fail(r,"retain overflow"); return -1; } /* room for all of them, so equal blocks need no counting */
        if (f->cells[head[j].cell].box) { fail(r,a1_cell_full(f->call,head[j].cell)); return -1; }
    }
    for (size_t left=wanted;left;++at) {
        if (at==im->capacity) { fail(r,"ticket table"); return -1; }
        left-=!im->tickets[at].box;
    }
    if (!a1_matched(r,f,i,k)) return -1;
    at=r->low;
    for (j=0;j<n;++j) {
        if (!head[j].name) continue;
        b=f->cells[j].box;
        (void)a1_fits(r,head+j,j+1,&b,&depth,NULL);
        while (im->tickets[at].box) ++at;
        cell *to=f->cells+head[j].cell;
        im->tickets[at]=(ticket){.box=b,.holder=to,.activation=f->number,.gen=im->tickets[at].gen,.site=i,.bound=f->bound};
        *to=(cell){b,at,im->tickets[at].gen};
        ++b->refs; live_acquire();
    }
    return (int)k;
}
/* A definition by rules is the root of its definition: its number of parameters stands in `choice`, that of its rules in `alternative`. Each
   place of a head names rows of the image's table of choices, and has a cell of its own if it ends in a variable. One head has variables
   only, so that every call finds a rule. No other site has heads. */
static bool valid_rules(const image *im,const node *p) {
    char number[3*sizeof(size_t)+1];
    if (p->op!=RULES) return !p->heads;
    if (!p->heads || p->parent || !p->alternative || p->arity!=p->alternative) return false;
    const pattern *q=p->heads;
    bool always=false;
    for (size_t k=0;k<p->alternative;++k) {
        size_t free=p->choice; /* the first cell after those of the parameters and of the variables so far */
        bool open=true;
        for (size_t j=0;j<p->choice;++j,++q) {
            if (!q->tags || (q->name?q->cell<free:q->cell || !q->depth)) return false;
            if (q->name) free=q->cell+1;
            open&=!q->depth;
            for (size_t d=0;d<q->depth;++d) {
                if (q->tags[d].choice>=im->choice_count) return false;
                snprintf(number,sizeof number,"%zu",q->tags[d].number);
                if (by_length(number,im->choices[q->tags[d].choice].count)>=0) return false;
            }
        }
        always|=open;
    }
    return always && !q->depth && !q->cell && !q->name; /* the place after the last one */
}
#endif
