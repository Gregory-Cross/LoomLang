"""Run under run_capped.py with python -B. No compilation or launch."""
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "machine")]
from a1_bundle import ROOT, bundle
from a1_recording import instrument


# Exact statements, independent of the recorder. A generic fprintf pattern
# could also admit a write in an argument or a changed discard predicate.
RUNTIME = "m1_runtime.c"
RECORDS = "m1_records.c"
FROZEN = ROOT / "frozen/A1"
AG01 = "batch-A/starts/AG01.json"
G08 = "batch-B/starts/G08.json"
CASES = (
    (AG01, (None, "A13", "IN1", "A14", "GROW_PROJECTION_1", "GROW_PAID_1")),
    (G08, (None,)),
    ("batch-B/starts/CB4.json", (None,)),
    ("addenda/POP2/starts/G07.json", (None,)),
    ("batch-B/starts/CB2.json", (None,)),
    ("batch-B/starts/G19.json", (None,)),
    ("addenda/POP2/starts/G25.json", (None,)),
    ("addenda/POP4/starts/NC1.json", (None,)),
    ("batch-B/starts/CB1.json", ("CB3",)),
    ("batch-B/starts/G05.json", ("TP2",)),
    ("batch-C/starts/DC6.json", (None, "DC6x")),
    ("batch-C/starts/DC5.json", (None,)),
    ("batch-C/starts/DC3.json", (None,)),
    ("batch-C/starts/G34.json", (None,)),
    ("batch-C/starts/DC2.json", ("DC2-twin",)),
    ("addenda/E2-A2A/starts/TI06.json", (None,)),
    ("addenda/E2-A2A/starts/PO1.json", (None,)),
    ("addenda/E2-A2A/starts/B4-G38.json", (None,)),
    ("addenda/E2-A2A/starts/PP1.json", (None,)),
)
EXPECTED = {
    RUNTIME: (
        ("if (b) live_allocated();",
         r'if (b) fprintf(stderr,"K1 allocated\n");'),
        ("m1_nat_clear(&b->n);",
         r'fprintf(stderr,"K1 discard/free refs=%zu\n",b->refs);'),
        ("*c=(cell){0};",
         r'fprintf(stderr,"K1 release %zu cleanup=%d activation=%llu refs=%zu\n",'
         r'i,cleanup,(unsigned long long)t->activation,b->refs); '
         r'const char *definition=f->caller?r->im->nodes[f->call].callee:r->im->definition; '
         r'for (size_t j=0; i!=SIZE_MAX && j<r->im->count; ++j) { '
         r'const node *n=r->im->nodes+j; '
         r'if (n->op==LET && n->binding==i && !strcmp(n->definition,definition)) '
         r'fprintf(stderr,"K2 binder release activation=%llu site=%s cleanup=%d\n",'
         r'(unsigned long long)t->activation,n->site,cleanup); }'),
        ("*r->result=*src;",
         r'fprintf(stderr,"K1 move %zu to projection\n",i);'),
        ('if (r->prefix==A1_LIMIT) { fail(r,"commit ordinal"); return SIZE_MAX; }',
         r'fprintf(stderr,"K1 preflight free=%zu prefix=%llu\n",i,(unsigned long long)r->prefix);'),
        ("r->spent.w+=",
         r'if (dst) fprintf(stderr,"K1 commit site=%zu refs=%zu\n",e->i,e->box->refs); '
         r'else fprintf(stderr,"K1 call commit site=%s activation=%llu prefix=%llu\n",'
         r'r->im->nodes[e->i].site,(unsigned long long)f->number,(unsigned long long)r->prefix);'),
        ("*dest=*pass;",
         r'fprintf(stderr,"K2 O5 caller=%llu call=%s slot_activation=%llu slot=%zu '
         r'ticket=%zu pool=%s formed=%llu refs=%zu\n",(unsigned long long)f->caller->number,'
         r'r->im->nodes[f->call].site,(unsigned long long)f->number,j,pass->index,'
         r'pass->box->id.pool?pass->box->id.pool:"-",(unsigned long long)pass->box->id.formed,'
         r'pass->box->refs);'),
        ("t->ordinal=f->origin.ordinal;",
         r'fprintf(stderr,"K2 O6 activation=%llu source=%zu caller=%llu destination=%zu '
         r'call=%s commit=%llu ticket=%zu\n",(unsigned long long)f->number,i,'
         r'(unsigned long long)f->caller->number,s->dest,s->site,'
         r'(unsigned long long)f->origin.ordinal,src->index);'),
        ("*dst=*src; t->holder=dst; *src=(cell){0};",
         r'fprintf(stderr,"K2 O7 activation=%llu site=%s binder=%zu ticket=%zu witness_commit=%llu\n",'
         r'(unsigned long long)f->number,s->site,s->binding,src->index,(unsigned long long)t->ordinal);'),
        ("*a=(argument_set){0};",
         r'fprintf(stderr,"K2 close caller=%llu site=%s cleanup=%d\n",'
         r'(unsigned long long)a->number,r->im->nodes[a->site].site,cleanup);'),
        ("(*reservation)->id=b->id;",
         r'fprintf(stderr,"K1 reserve name=%llu\n",(unsigned long long)b->id.formed);'),
        ("if (e.state!=HOST) {",
         r'if (primitive) fprintf(stderr,"K1 stage outcome=%d box=%d hit=%d name=%llu\n",'
         r'e.state,e.box!=NULL,e.hit,(unsigned long long)(e.box?e.box->id.formed:0));'),
        ("if (e.box && !e.box->refs) discard(r,e.box);",
         r'fprintf(stderr,"K1 cancel discarded=%d prefix=%llu key=%d\n",'
         r'e.box && !e.box->refs,(unsigned long long)r->prefix,k!=NULL);'),
        ("if (primitive && e.box && !e.box->refs) discard(r,e.box);",
         r'if (r->fault || r->resource) '
         r'fprintf(stderr,"K1 abandon discarded=%d prefix=%llu fault=%d resource=%d key=%d\n",'
         r'primitive && e.box && !e.box->refs,(unsigned long long)r->prefix,'
         r'r->fault!=NULL,r->resource!=NULL,k!=NULL);'),
        ("e.before=true; e.cause=r->o->stop_cause;",
         r'fprintf(stderr,"K3 scheduled site=%s visit=%llu prefix=%llu\n",s->site,'
         r'(unsigned long long)*v,(unsigned long long)r->prefix);'),
        ("if (deep) { e.state=HOST; r->controlled=true; } else",
         r'if (s->op==CALL) fprintf(stderr,"K3 hold site=%s activation=%llu level=%zu tail=%d cause=%s\n",'
         r's->site,(unsigned long long)f->number,f->level,tail,e.cause);'),
        ("*to=*from;",
         r'fprintf(stderr,"K3 O8 move site=%s from=%llu to=%llu source=%zu slot=%zu ticket=%zu witness=%llu\n",'
         r's->site,(unsigned long long)f->number,(unsigned long long)r->activation,'
         r'r->im->nodes[s->args[j]].dest,j,from->index,(unsigned long long)t->ordinal);'),
        ("f->number=r->activation;",
         r'fprintf(stderr,"K3 O8 adopt from=%llu to=%llu level=%zu entry_call=%zu entry_commit=%llu bound=%llu\n",'
         r'(unsigned long long)f->number,(unsigned long long)r->activation,f->level,f->call,'
         r'(unsigned long long)f->origin.ordinal,(unsigned long long)r->prefix);'),
        ("A1_OBS(r,A1_CONTROL,c->box && t->holder==c && t->activation==f->number && f->number+1==r->activation);",
         r'fprintf(stderr,"K3 retained %zu activation=%llu ordinal=%llu next=%llu\n",i,'
         r'(unsigned long long)t->activation,(unsigned long long)t->ordinal,(unsigned long long)r->activation);'),
    ),
    RECORDS: (
        ("bool linked=!strcmp",
         r'fprintf(stderr,"K1 projection result=%d\n",b!=NULL);'),
    ),
}
# Only an image of edition E2 has these lines.
POOL = (
    ("c->made[i]=b; r->pool[r->registered++]=b;",
     r'fprintf(stderr,"K4 made %s\n",b->id.pool);'),
    ("r->input=c->made[c->offered];",
     r'fprintf(stderr,"K4 root %s\n",c->made[c->offered]->id.pool);'),
    ("r->literals[r->im->written[i]]=c->made[c->literal[i]];",
     r'fprintf(stderr,"K4 root %s\n",c->made[c->literal[i]]->id.pool);'),
    ("if (!--b->refs) { died(r,b); released=release_slots(r); }",
     r'char text[96]; fprintf(stderr,"K4 drop %s %zu to %zu\n",block_name(text,sizeof text,b),b->refs,b->refs-1);'),
    ("if (!--b->refs) died(r,b);",
     r'char text[96],holder[96]; fprintf(stderr,"K4 drop %s %zu to %zu slot %zu of %s\n",'
     r'block_name(text,sizeof text,b),b->refs,b->refs-1,i,block_name(holder,sizeof holder,t));'),
)


def expected(path):
    return {**EXPECTED, RUNTIME: EXPECTED[RUNTIME] + POOL} if "E2-A2A" in path else EXPECTED


class RecordingGuard(unittest.TestCase):
    def check_insertions(self, original, actual, table):
        self.assertEqual(list(actual), list(original))
        self.assertEqual({k for k in original if original[k] != actual[k]}, set(table))
        for unit, pairs in table.items():
            restored = actual[unit].splitlines(keepends=True)
            for anchor, statement in pairs:
                marker = anchor.encode()
                self.assertEqual(original[unit].count(marker), 1, anchor)
                self.assertEqual(actual[unit].count(marker), 1, anchor)
                index = next(i for i, line in enumerate(restored) if line.lstrip().startswith(marker))
                self.assertGreater(index, 0)
                indent = restored[index][:restored[index].index(marker)]
                self.assertEqual(restored.pop(index - 1), indent + b"{ " + statement.encode() + b" }\n")
            self.assertEqual(b"".join(restored), original[unit], unit)

    def test_card5(self):
        for path, plants in CASES:
            raw = (FROZEN / path).read_bytes()
            for plant in plants:
                with self.subTest(start=path, plant=plant):
                    units, meta = bundle(raw, "development", plant, 160)
                    if path == G08:
                        self.assertIn(b"a1_receive(r,&f,1,pass+1)", units["program.c"])
                    original = units.copy()
                    actual = instrument(units, meta)
                    self.assertEqual(units, original)
                    self.check_insertions(original, actual, expected(path))

    def test_missing_and_repeated_anchors(self):
        for path in (AG01, G08, "addenda/E2-A2A/starts/PP1.json"):
            units, meta = bundle((FROZEN / path).read_bytes(), "development", None, 160)
            for unit, pairs in expected(path).items():
                for anchor, _ in pairs:
                    marker = anchor.encode()
                    for copies in (0, 2):
                        with self.subTest(start=path, anchor=anchor, copies=copies):
                            changed = units.copy()
                            changed[unit] = units[unit].replace(marker, marker * copies)
                            with self.assertRaises(ValueError) as exc:
                                instrument(changed, meta)
                            self.assertEqual(exc.exception.args, (anchor,))

    def test_rejects_unselected_images(self):
        raw = (FROZEN / AG01).read_bytes()
        production = bundle(raw, "production", None, 0)
        changed_start = bundle(raw + b" ", "development", None, 160)
        clean_cb1 = bundle((FROZEN / "batch-B/starts/CB1.json").read_bytes(),
                           "development", None, 160)
        data, meta = bundle(raw, "development", None, 160)
        crossed_pairs = [(data, dict(meta, plant=plant)) for plant in ("CB3", "TP2", "A15")]
        for units, candidate in (production, changed_start, clean_cb1, *crossed_pairs):
            with self.subTest(mode=candidate["mode"], start=candidate["source"], plant=candidate["plant"]):
                with self.assertRaisesRegex(ValueError, "^recording selection$"):
                    instrument(units, candidate)
        with self.assertRaisesRegex(ValueError, "^recording source$"):
            instrument(production[0], meta)


if __name__ == "__main__":
    unittest.main()
