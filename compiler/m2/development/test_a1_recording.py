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
EXPECTED = {
    RUNTIME: (
        ("if (b) live_allocated();",
         r'if (b) fprintf(stderr,"K1 allocated\n");'),
        ("if (b) { m1_nat_clear(&b->n); free(b); live_freed(); }",
         r'if (b) fprintf(stderr,"K1 discard/free refs=%zu\n",b->refs);'),
        ("*c=(cell){0};",
         r'fprintf(stderr,"K1 release %zu cleanup=%d\n",i,cleanup);'),
        ("*r->result=*src;",
         r'fprintf(stderr,"K1 move %zu to projection\n",i);'),
        ("if (r->prefix==A1_LIMIT)",
         r'fprintf(stderr,"K1 preflight free=%zu prefix=%llu\n",i,(unsigned long long)r->prefix);'),
        ("r->spent.w+=",
         r'fprintf(stderr,"K1 commit site=%zu refs=%zu\n",e->i,e->box->refs);'),
        ("(*reservation)->id=b->id;",
         r'fprintf(stderr,"K1 reserve name=%llu\n",(unsigned long long)b->id.formed);'),
        ("if (e.state!=HOST) {",
         r'if (primitive) fprintf(stderr,"K1 stage outcome=%d box=%d hit=%d name=%llu\n",'
         r'e.state,e.box!=NULL,e.hit,(unsigned long long)(e.box?e.box->id.formed:0));'),
        ("if (e.box && !e.box->refs) discard(e.box);",
         r'fprintf(stderr,"K1 cancel discarded=%d prefix=%llu\n",'
         r'e.box && !e.box->refs,(unsigned long long)r->prefix);'),
        ("r->stop=e.state;",
         r'if(e.state==HOST) fprintf(stderr,"K1 cancel prefix=%llu\n",(unsigned long long)r->prefix);'),
        ("if (primitive && e.box && !e.box->refs) discard(e.box);",
         r'if (r->fault || r->resource) fprintf(stderr,"K1 abandon discarded=%d prefix=%llu\n",'
         r'primitive && e.box && !e.box->refs,(unsigned long long)r->prefix);'),
    ),
    RECORDS: (
        ("bool linked=!strcmp",
         r'fprintf(stderr,"K1 projection result=%d\n",b!=NULL);'),
    ),
}


class RecordingGuard(unittest.TestCase):
    def check_insertions(self, original, actual):
        self.assertEqual(list(actual), list(original))
        self.assertEqual({k for k in original if original[k] != actual[k]}, set(EXPECTED))
        for unit, pairs in EXPECTED.items():
            restored = actual[unit].splitlines(keepends=True)
            for anchor, statement in pairs:
                marker = anchor.encode()
                self.assertEqual(original[unit].count(marker), 1, anchor)
                self.assertEqual(actual[unit].count(marker), 1, anchor)
                index = next(i for i, line in enumerate(restored) if line.lstrip().startswith(marker))
                self.assertGreater(index, 0)
                indent = restored[index][:restored[index].index(marker)]
                self.assertEqual(restored.pop(index - 1), indent + b"{ " + statement.encode() + b"  }\n")
            self.assertTrue(b"".join(restored) == original[unit], unit)

    def test_card5(self):
        raw = (ROOT / "frozen/A1/batch-A/starts/AG01.json").read_bytes()
        for plant in (None, "A13", "IN1", "A14"):
            with self.subTest(case=plant or "AG01"):
                units, meta = bundle(raw, "development", plant, 160)
                original = units.copy()
                actual = instrument(units, meta)
                self.assertEqual(units, original)
                self.check_insertions(original, actual)

    def test_missing_and_repeated_anchors(self):
        raw = (ROOT / "frozen/A1/batch-A/starts/AG01.json").read_bytes()
        units, meta = bundle(raw, "development", None, 160)
        for unit, pairs in EXPECTED.items():
            for anchor, _ in pairs:
                marker = anchor.encode()
                for copies in (0, 2):
                    with self.subTest(anchor=anchor, copies=copies):
                        changed = units.copy()
                        changed[unit] = units[unit].replace(marker, marker * copies)
                        with self.assertRaises(ValueError) as exc:
                            instrument(changed, meta)
                        self.assertEqual(exc.exception.args, (anchor,))


if __name__ == "__main__":
    unittest.main()
