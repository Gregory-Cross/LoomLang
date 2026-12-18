"""Make a separate diagnostic development image. Never use its stderr for agreement."""
def instrument(units,meta):
    if meta["mode"]!="development" or meta["plant"] not in (None,"A13","IN1","A14"):
        raise ValueError("recording selection")
    units=units.copy()
    def put(file,anchor,statement):
        text=units[file].decode()
        if text.count(anchor)!=1:
            raise ValueError(anchor)
        # Keep the original line intact, including its indentation.
        pos=text.index(anchor)
        indent=text[text.rfind("\n",0,pos)+1:pos]
        if indent.strip():
            raise ValueError(anchor)
        units[file]=(text[:pos]+"{ "+statement+" }\n"+indent+text[pos:]).encode()
    unit="m1_runtime.c"
    put(unit,"if (b) live_allocated();",'if (b) fprintf(stderr,"K1 allocated\\n"); ')
    put(unit,"if (b) { m1_nat_clear(&b->n); free(b); live_freed(); }",'if (b) fprintf(stderr,"K1 discard/free refs=%zu\\n",b->refs); ')
    put(unit,"*c=(cell){0};",'fprintf(stderr,"K1 release %zu cleanup=%d\\n",i,cleanup); ')
    put(unit,"*r->result=*src;",'fprintf(stderr,"K1 move %zu to projection\\n",i); ')
    put(unit,"if (r->prefix==A1_LIMIT)",'fprintf(stderr,"K1 preflight free=%zu prefix=%llu\\n",i,(unsigned long long)r->prefix); ')
    put(unit,"r->spent.w+=", 'fprintf(stderr,"K1 commit site=%zu refs=%zu\\n",e->i,e->box->refs); ')
    put(unit,"(*reservation)->id=b->id;", 'fprintf(stderr,"K1 reserve name=%llu\\n",(unsigned long long)b->id.formed); ')
    put(unit,"if (e.state!=HOST) {", 'if (primitive) fprintf(stderr,"K1 stage outcome=%d box=%d hit=%d name=%llu\\n",e.state,e.box!=NULL,e.hit,(unsigned long long)(e.box?e.box->id.formed:0)); ')
    # Mirror each discard predicate before the block can be freed. The
    # cancel label also sees normal fallthrough, including a handled HOST.
    put(unit,"if (e.box && !e.box->refs) discard(e.box);",
        'fprintf(stderr,"K1 cancel discarded=%d prefix=%llu\\n",e.box && !e.box->refs,(unsigned long long)r->prefix); ')
    put(unit,"if (primitive && e.box && !e.box->refs) discard(e.box);",
        'if (r->fault || r->resource) fprintf(stderr,"K1 abandon discarded=%d prefix=%llu\\n",primitive && e.box && !e.box->refs,(unsigned long long)r->prefix); ')
    put(unit,"r->stop=e.state;", 'if(e.state==HOST) fprintf(stderr,"K1 cancel prefix=%llu\\n",(unsigned long long)r->prefix); ')
    put("m1_records.c","bool linked=!strcmp",'fprintf(stderr,"K1 projection result=%d\\n",b!=NULL); ')
    return units
