"""Faults planted in a scratch copy. Each must be seen by the tool that is named; else the tool proves nothing.  python reader_plants.py [part of a name]"""
import os, subprocess, sys, time
import build
import lab

CHILD, RUN, NAT, A1 = "child.c", "m1_runtime.c", "m1_nat.c", "m1_admission.c"
PLANTS = [  # name, edition, tool, config, edits
    ("the text buffer is one byte less than an open string needs (body of main)", 3, "fuzz", "fuzz-asan", [("reader_harness.c", "unsigned char *text=malloc(length+1);", "unsigned char *text=malloc(length>3?length-3:1);")]),
    ("the same in main itself", 2, "fuzz", "fuzz-asan", [(CHILD, "unsigned char *text = malloc(length + 1);", "unsigned char *text = malloc(length > 3 ? length - 3 : 1);")]),
    ("main keeps the slots", 2, "fuzz", "fuzz-asan", [(CHILD, "    free(w.slots);\n", "")]),
    ("main keeps the slots", 2, "check", "gcc-asan", [(CHILD, "    free(w.slots);\n", "")]),
    ("the path of a ground is kept", 3, "check", "gcc-asan", [(RUN, "    free(r->found.path);\n", "")]),
    ("the path of a ground is kept", 3, "fuzz", "fuzz-asan", [(RUN, "    free(r->found.path);\n", "")]),
    ("an entry of the pool has unset fields", 2, "check", "clang-msan", [(CHILD, "m1_natural_entry entry = {.key = key};", "m1_natural_entry entry; entry.key = key;")]),
    ("an entry of the pool has unset fields", 3, "fuzz", "fuzz-msan", [(CHILD, "m1_natural_entry entry = {.key = key};", "m1_natural_entry entry; entry.key = key;")]),
    ("the reader forgets where its bytes end", 1, "check", "gcc-asan", [(CHILD, "return w->next == w->end ? EOF : *w->next;", "return *w->next;")]),
    ("a numeral may begin with 0", 3, "check", "gcc-asan", [(CHILD, "    if (zero && digit(peek(w))) return NULL;\n", "")]),
    ("a member may stand twice", 1, "check", "gcc-asan", [(CHILD, "(seen & (1u << i)) ||", "")]),
    ("a UTF-8 surrogate passes", 1, "check", "gcc-asan", [(CHILD, "return *scalar >= minimum && *scalar <= 0x10ffff &&\n           !(*scalar >= 0xd800 && *scalar <= 0xdfff);", "return *scalar >= minimum && *scalar <= 0x10ffff;")]),
    ("bytes after the offer pass", 2, "check", "gcc-asan", [(CHILD, "(blanks(w),w->next!=w->end) ||", "")]),
    ("a cycle is not seen", 2, "check", "gcc-asan", [(RUN, 'if (c->state[child]==OPEN) return fail(r,"catalogue: an entry contains itself");', "if (c->state[child]==OPEN) { ++c->next[i]; continue; }")]),
    ("a slot's release is not counted", 3, "check", "gcc-asan", [(RUN, "        count_slot(r,t);\n", "")]),
    ("a refused allocation is not noticed", 3, "refuse", "gcc-asan", [(RUN, "if (!c->value || !c->reserved || !c->counted || !c->entered)", "if (!c->value || !c->reserved)")]),
    ("a refused allocation is not noticed", 3, "fuzz-refuse", "fuzz-asan", [(RUN, "if (!c->value || !c->reserved || !c->counted || !c->entered)", "if (!c->value || !c->reserved)")]),
    ("the storage of a result is one limb short", 1, "fuzz", "fuzz-asan", [(A1, "uint32_t *p=calloc(n,sizeof *p);", "uint32_t *p=calloc(n>1?n-1:n,sizeof *p);")]),
]


def run(name, edition, tool, config, edits, seconds=100):
    program = build.reader(edition, config, edits)
    t0 = time.time()
    if tool.startswith("fuzz"):
        import reader_gen
        seeds = build.OUT / f"seeds-E{edition}"
        seeds.mkdir(parents=True, exist_ok=True)
        reader_gen.seeds(edition, seeds, 300)
        for n, raw in build.programs(edition):
            (seeds / (n.replace("/", "-") + "-ordinary")).write_bytes(lab.offer_of(raw, "ordinary", True)[:-1])
        env = dict(lab.ENV, READER_WRITES="400", ASAN_OPTIONS="detect_leaks=1:detect_stack_use_after_return=1:allocator_may_return_null=1:exitcode=99", **({"READER_REFUSE": "1"} if tool == "fuzz-refuse" else {}))
        folder = build.OUT / "plant-finds"; folder.mkdir(exist_ok=True)
        done = subprocess.run([program, seeds, f"-max_total_time={seconds}", "-seed=3", "-max_len=5000", f"-artifact_prefix={folder}/"], capture_output=True, env=env)
        text, bad = done.stderr.decode(errors="replace"), done.returncode
    else:
        import collections, random, reader_check, reader_gen
        source, bad, text = reader_gen.documents(edition, random.Random(f"plant {edition}")), [], ""
        while not bad and time.time() - t0 < seconds:
            bad = reader_check.batch(program, edition, [next(source) for _ in range(40 if tool == "refuse" else 400)], tool == "refuse", collections.Counter(), 100 if tool == "refuse" else 2000)
        text = "\n".join(str(b[2]) if b[0] in ("exit", "the program ended") else f"{b[0]}: {str(b[1:-1])[:120]}" for b in bad[-1:])
    line = next((l for l in text.splitlines() if "ERROR: " in l or "runtime error" in l or "WARNING: Memory" in l or "harness: " in l or "another answer" in l), text[-100:] if bad else "")
    line = line.split("ERROR: ")[-1].split("WARNING: ")[-1].split("runtime error: ")[-1].split(" on address")[0].split(" on unknown")[0]
    print(f"{'seen' if bad else 'NOT SEEN'} | E{edition} {tool} {config} | {name} | {line[:150]} | {time.time()-t0:.0f} s", flush=True)
    return bool(bad)


if __name__ == "__main__":
    part = sys.argv[1] if len(sys.argv) > 1 else ""
    sys.exit(not all([run(*p) for p in PLANTS if part in p[0]]))
