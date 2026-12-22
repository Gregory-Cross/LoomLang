"""Make a separate diagnostic development image. Never use its stderr for agreement."""
from hashlib import sha256


# SHA-256 of each frozen start's raw bytes, as carried in bundle metadata.
# check_pins.py reads these rows by position. Keep their order.
_PLANTS = {
    "a0db8c9f7d583c392ccab513d9db8d728a50eb32d8b3f13184020cf5ac8bcfe3": (None,),  # LET3
    "ce3bc5ef0986960d1cac90a677a64b6e15772bccc1ad4e6a5dc5f29fbe153f34": (None,),  # LET4
    "8555d1a8b7bf5e742f7666ff33a6eb8c36bbce06b113486d2c067b84c6150393": (None, "A13", "IN1", "A14", "GROW_PROJECTION_1", "GROW_PAID_1"),  # AG01
    "ade31c7b56c51e04932bd162ce4be29de421d767cd4bc3ab1f01290e4dd17de1": (None,),  # G08
    "01b2a415db0590cfe0542b460977c8c4d1b9abe39da0d16f8adf602310f9091b": (None,),  # CB4
    "9ca2c9ec5ed380c3fdac0cae624ac0202a109b9d6d0a1b9af16a435426c8cb9a": (None,),  # G07
    "ac0f3422aa6bf57c1bfb98210db13c09c4c215e82e93631328f542422b4e66f0": (None,),  # CB2
    "3b54086cdd4b79af393c09799972f681f7e5fb16751ae093660816f69a18f21c": (None,),  # G19
    "025d662270bbf551be2a38c99efac57737a87c7fe89e6ea331b7b768bce562a1": (None,),  # G25
    "8625f6fb148b30af3d59d5203ffc36fb36b30baaf316cbc725d1c8f9b0160eca": (None,),  # NC1
    "6273777823de67419914ef12711fb9cadc16c39261463738338d62bc82474a6d": ("CB3",),  # CB1
    "8086ba76174849142c4315b0fcd0b24b7c6a880960c06d9caaa1f0cdec4acb61": ("TP2",),  # G05
    "a9e4eae0385167ae00c07be273b95c79b045775b5764a32199b570e21995bf8e": (None, "DC6x"),  # DC6
    "a9931c70e85611015e1f34c8bc97cbf22200caec0637c205eaa237222541d345": (None,),  # DC5
    "0657490e688a09e039e662efacfa4e739f2891928ad0639e56de0ffda1f3d563": (None,),  # DC3
    "9a19e502727ac38ce3cb1de297f54ad7cd67996d0e8bd8ceaca102e73a8a364b": (None,),  # G34
    "d85879f13541f0276baf78f68d3dd3f57671fb7347dbf56eba9a1345ad40bb10": ("DC2-twin",),  # DC2
    "76f6526cda2901cd5492e6d464f993b0b6920be709ac366c76fae16ab4b0037f": (None,),  # TI06, edition E2
    "c2179f563776d1a83e36f1228e40b4334d7869516a182cf995a7ab0cad637461": (None,),  # PO1
    "51e4dedced7bdb5ce75178fe6985c9adaf5afc79c6bd7d9df0cda3011d98bbf5": (None,),  # B4-G38, the start of SH1
    "a7c73f5994e9323956fc351a6c798c65c4bf730e64e9b4545b75435388f92ad0": (None,),  # PP1
}


def instrument(units, meta):
    if meta["mode"] != "development" or meta["plant"] not in _PLANTS.get(meta["source"], ()):
        raise ValueError("recording selection")
    recorded = units.copy()

    def put(file, anchor, statement):
        text = recorded[file].decode()
        if text.count(anchor) != 1:
            raise ValueError(anchor)
        # Keep the original line intact, including its indentation.
        pos = text.index(anchor)
        indent = text[text.rfind("\n", 0, pos) + 1:pos]
        if indent.strip():
            raise ValueError(anchor)
        recorded[file] = (text[:pos] + "{ " + statement + " }\n" + indent + text[pos:]).encode()

    unit = "m1_runtime.c"
    put(unit, "if (b) live_allocated();",
        r'if (b) fprintf(stderr,"K1 allocated\n");')
    put(unit, "m1_nat_clear(&b->n);",
        r'fprintf(stderr,"K1 discard/free refs=%zu\n",b->refs);')
    put(unit, "*c=(cell){0};",
        r'fprintf(stderr,"K1 release %zu cleanup=%d activation=%llu refs=%zu\n",'
        r'i,cleanup,(unsigned long long)t->activation,b->refs); '
        r'const char *definition=f->caller?r->im->nodes[f->call].callee:r->im->definition; '
        r'for (size_t j=0; i!=SIZE_MAX && j<r->im->count; ++j) { '
        r'const node *n=r->im->nodes+j; '
        r'if (n->op==LET && n->binding==i && !strcmp(n->definition,definition)) '
        r'fprintf(stderr,"K2 binder release activation=%llu site=%s cleanup=%d\n",'
        r'(unsigned long long)t->activation,n->site,cleanup); }')
    put(unit, "*r->result=*src;",
        r'fprintf(stderr,"K1 move %zu to projection\n",i);')
    put(unit, 'if (r->prefix==A1_LIMIT) { fail(r,"commit ordinal"); return SIZE_MAX; }',
        r'fprintf(stderr,"K1 preflight free=%zu prefix=%llu\n",i,(unsigned long long)r->prefix);')
    put(unit, "r->spent.w+=",
        r'if (dst) fprintf(stderr,"K1 commit site=%zu refs=%zu\n",e->i,e->box->refs); '
        r'else fprintf(stderr,"K1 call commit site=%s activation=%llu prefix=%llu\n",'
        r'r->im->nodes[e->i].site,(unsigned long long)f->number,(unsigned long long)r->prefix);')
    put(unit, "*dest=*pass;",
        r'fprintf(stderr,"K2 O5 caller=%llu call=%s slot_activation=%llu slot=%zu '
        r'ticket=%zu pool=%s formed=%llu refs=%zu\n",(unsigned long long)f->caller->number,'
        r'r->im->nodes[f->call].site,(unsigned long long)f->number,j,pass->index,'
        r'pass->box->id.pool?pass->box->id.pool:"-",(unsigned long long)pass->box->id.formed,'
        r'pass->box->refs);')
    put(unit, "t->ordinal=f->origin.ordinal;",
        r'fprintf(stderr,"K2 O6 activation=%llu source=%zu caller=%llu destination=%zu '
        r'call=%s commit=%llu ticket=%zu\n",(unsigned long long)f->number,i,'
        r'(unsigned long long)f->caller->number,s->dest,s->site,'
        r'(unsigned long long)f->origin.ordinal,src->index);')
    put(unit, "*dst=*src; t->holder=dst; *src=(cell){0};",
        r'fprintf(stderr,"K2 O7 activation=%llu site=%s binder=%zu ticket=%zu witness_commit=%llu\n",'
        r'(unsigned long long)f->number,s->site,s->binding,src->index,(unsigned long long)t->ordinal);')
    put(unit, "*a=(argument_set){0};",
        r'fprintf(stderr,"K2 close caller=%llu site=%s cleanup=%d\n",'
        r'(unsigned long long)a->number,r->im->nodes[a->site].site,cleanup);')
    put(unit, "(*reservation)->id=b->id;",
        r'fprintf(stderr,"K1 reserve name=%llu\n",(unsigned long long)b->id.formed);')
    put(unit, "if (e.state!=HOST) {",
        r'if (primitive) fprintf(stderr,"K1 stage outcome=%d box=%d hit=%d name=%llu\n",'
        r'e.state,e.box!=NULL,e.hit,(unsigned long long)(e.box?e.box->id.formed:0));')
    # Sample private objects before their discard or forget.
    put(unit, "if (e.box && !e.box->refs) discard(r,e.box);",
        r'fprintf(stderr,"K1 cancel discarded=%d prefix=%llu key=%d\n",'
        r'e.box && !e.box->refs,(unsigned long long)r->prefix,k!=NULL);')
    put(unit, "if (primitive && e.box && !e.box->refs) discard(r,e.box);",
        r'if (r->fault || r->resource) '
        r'fprintf(stderr,"K1 abandon discarded=%d prefix=%llu fault=%d resource=%d key=%d\n",'
        r'primitive && e.box && !e.box->refs,(unsigned long long)r->prefix,'
        r'r->fault!=NULL,r->resource!=NULL,k!=NULL);')
    put(unit, "e.before=true; e.cause=r->o->stop_cause;",
        r'fprintf(stderr,"K3 scheduled site=%s visit=%llu prefix=%llu\n",s->site,'
        r'(unsigned long long)*v,(unsigned long long)r->prefix);')
    put(unit, "if (deep) { e.state=HOST; r->controlled=true; } else",
        r'if (s->op==CALL) fprintf(stderr,"K3 hold site=%s activation=%llu level=%zu tail=%d cause=%s\n",'
        r's->site,(unsigned long long)f->number,f->level,tail,e.cause);')
    put(unit, "*to=*from;",
        r'fprintf(stderr,"K3 O8 move site=%s from=%llu to=%llu source=%zu slot=%zu ticket=%zu witness=%llu\n",'
        r's->site,(unsigned long long)f->number,(unsigned long long)r->activation,'
        r'r->im->nodes[s->args[j]].dest,j,from->index,(unsigned long long)t->ordinal);')
    put(unit, "f->number=r->activation;",
        r'fprintf(stderr,"K3 O8 adopt from=%llu to=%llu level=%zu entry_call=%zu entry_commit=%llu bound=%llu\n",'
        r'(unsigned long long)f->number,(unsigned long long)r->activation,f->level,f->call,'
        r'(unsigned long long)f->origin.ordinal,(unsigned long long)r->prefix);')
    # DC6x keeps the old formal. U7 has no field for its witness, so print it here.
    put(unit, "A1_OBS(r,A1_CONTROL,c->box && t->holder==c && t->activation==f->number && f->number+1==r->activation);",
        r'fprintf(stderr,"K3 retained %zu activation=%llu ordinal=%llu next=%llu\n",i,'
        r'(unsigned long long)t->activation,(unsigned long long)t->ordinal,(unsigned long long)r->activation);')
    put("m1_records.c", "bool linked=!strcmp",
        r'fprintf(stderr,"K1 projection result=%d\n",b!=NULL);')

    if b"#define LOOM_A2" in units[unit]:
        # Edition E2: the pool's roots and blocks in the order of their making, and each drop with the count before
        # and after it. The live record has only totals.
        put(unit, "c->made[i]=b; r->pool[r->registered++]=b;",
            r'fprintf(stderr,"K4 made %s\n",b->id.pool);')
        put(unit, "r->input=c->made[c->offered];",
            r'fprintf(stderr,"K4 root %s\n",c->made[c->offered]->id.pool);')
        put(unit, "r->literals[r->im->written[i]]=c->made[c->literal[i]];",
            r'fprintf(stderr,"K4 root %s\n",c->made[c->literal[i]]->id.pool);')
        put(unit, "if (!--b->refs) { died(r,b); released=release_slots(r); }",
            r'char text[96]; fprintf(stderr,"K4 drop %s %zu to %zu\n",block_name(text,sizeof text,b),b->refs,b->refs-1);')
        put(unit, "if (!--b->refs) died(r,b);",
            r'char text[96],holder[96]; fprintf(stderr,"K4 drop %s %zu to %zu slot %zu of %s\n",'
            r'block_name(text,sizeof text,b),b->refs,b->refs-1,i,block_name(holder,sizeof holder,t));')

    if {name: sha256(source).hexdigest() for name, source in units.items()} != meta["sources"]:
        raise ValueError("recording source")
    return recorded
