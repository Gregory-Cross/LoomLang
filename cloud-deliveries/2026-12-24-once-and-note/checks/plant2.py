"""One wrong line in a copy of the patched runtime each, and the checks that must see it. argv: name"""
import os, pathlib, shutil, subprocess, sys
S = pathlib.Path(os.environ["S"]); R = "compiler/m2/runtime/"
F = {"copied-too-early": ("a1_records.c", "    const line *ready=ok && e->lined?&r->fallback:NULL;", "    const line *ready=ok && r->fallback.part[3].to?&r->fallback:NULL;", "a line without a ready one copies the last one's parts"),
     "phase-in-the-part": ("a1_records.c", '    END(2)\n    P(",\\"phase\\":"); S(phase);', '    P(",\\"phase\\":"); S(phase);\n    END(2)', "a part that says something else in the paid line"),
     "stage-in-the-part": ("a1_records.c", '    P(",\\"unreserved\\":"); available(l,r,after); P("},");\n    END(0)', '    P(",\\"unreserved\\":"); available(l,r,after); P("}");\n    END(0) P(",");', "a comma less in front (must be harmless: the text is the same)"),
     "no-ready-line": ("a1_runtime.c", "    a1_record(r,f,e,&r->fallback);", "    if (e->before || HOLDS(r,e->i)) a1_record(r,f,e,&r->fallback);", "the trial: the ready line is dropped"),
     "ready-only-the-room": ("a1_runtime.c", "    line *send=r->pending.data?&r->pending:e.state==HOST?&r->fallback:&record;", "    if (e.state==HOST && !r->controlled) { r->fallback.length=0; a1_record(r,f,&e,&r->fallback); }\n    line *send=r->pending.data?&r->pending:e.state==HOST?&r->fallback:&record;", "the stop line spelled again after the hold"),
     "text-stops-at-quote": ("a1_records.c", "        append(l, (const char *)plain, (size_t)(p - plain));\n        if (!*p) break;", "        append(l, (const char *)plain, (size_t)(p - plain));\n        if (!*p || *p==31) break;", "a control character ends the text"),
     "limit-one-late": ("a1_records.c", "n > l->limit - l->length)", "n > l->limit - l->length + (n>99))", "a copied part may be one byte too long"),
     "part-not-ended": ("a1_records.c", "#define END(k) l->part[k].to=l->length; }", "#define END(k) l->part[k].to=l->length-(k==3 && l->length>=l->capacity-40); }", "a byte lost where storage has just been used up")}
if __name__ == "__main__":
    n = sys.argv[1]; f, a, b, why = F[n]; t = S/("p-" + n); shutil.copytree(S/"once/compiler/m2", t/"compiler/m2", dirs_exist_ok=True); s = (S/"once"/R/f).read_text(); assert s.count(a) == 1, (n, s.count(a)); (t/R/f).write_text(s.replace(a, b)); print(n, "-", why)
