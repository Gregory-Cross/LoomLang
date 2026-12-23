"""Put the author's fragment into a copy of a1_runtime.c. python3 -B integrate.py RUNTIME.c FRAGMENT OUT.c [MUTANT]
Each edit of the runtime must fit exactly once. Only the branch of LOOM_A3 changes. MUTANT: a name of mutants.py, or 'today:NAME'
for a mutant of today's text without the fragment."""
import sys
from pathlib import Path
import mutants

def once(text, old, new):
    if text.count(old) != 1: raise SystemExit("not once (%d): %r" % (text.count(old), old[:90]))
    return text.replace(old, new)

def both(new, old): return "#ifdef LOOM_A3\n" + new.rstrip() + "\n#else\n" + old.rstrip() + "\n#endif\n"

def integrate(t, fragment):
    first = fragment[fragment.index("#include <limits.h>"):fragment.index("/* Replace E3 catalogue's keys/handles")]
    second = fragment[fragment.index("typedef struct { const run *r; const catalogue *c; }"):fragment.index("/* Integration sketch")]
    a = t.index("typedef struct { const char **text; size_t *at,mask; } text_index;"); b = t.index("typedef enum { NEW,OPEN,CHECKED,MADE } progress;")
    t = t[:a] + both(first + "typedef ordered_text text_index;\n", t[a:b]) + t[b:]
    contents = "    size_t *contents;     /* a table as in text_index, by content */\n"
    t = once(t, contents, both("    check_index contents;\n", contents))
    # the functions of today's text index
    a = t.index("static bool open_index("); b = t.index("#ifdef LOOM_A3\nstatic bool is_natural(")
    t = t[:a] + "#ifndef LOOM_A3\n" + t[a:b] + "#endif\n" + t[b:]
    # hash, equality and entry of contents: one text for E2 and E3 today. The E3 parts of it are dead now, the E2 parts stay
    a = t.index("static size_t content_hash(const run *r,const catalogue *c,size_t i) {")
    b = t.index("#ifdef LOOM_A3\nstatic bool read_natural(")
    t = t[:a] + both(second, t[a:b]) + t[b:]
    # the names of the calls: thin forwards, so descend and the lookups keep their text
    t = once(t, "#ifdef LOOM_A3\nstatic bool read_natural(", """#ifdef LOOM_A3
#define find_text find_ordered_text
#define enter_content enter_ordered_content
static bool read_natural(""")
    line = "    c->contents=calloc(size,sizeof *c->contents);\n"
    t = once(t, line, "#ifndef LOOM_A3\n" + line + "#endif\n")
    old = """    if (!open_index(&c->keys,n,size) || !open_index(&c->handles,o->admission_count,table_size(o->admission_count)) ||
        !c->contents || """
    t = once(t, old, both("    if (!open_ordered_text(&c->keys,n) || !open_ordered_text(&c->handles,o->admission_count) || !check_open(&c->contents,n) ||\n        ", old))
    for index, count, text, words in (("keys", "n", "o->pool[i].key", "a label occurs twice"), ("handles", "o->admission_count", "o->admissions[i].handle", "a handle occurs twice")):
        old = '        if (!enter_text(&c->%s,i,%s)) return fail(r,"catalogue: %s");\n' % (index, text, words)
        t = once(t, old, both('        if (!check_insert_result(r,enter_ordered_text(&c->%s,i,%s),"catalogue: %s")) return false;\n' % (index, text, words), old))
    old = "    free(c->keys.text); free(c->keys.at); free(c->handles.text); free(c->handles.at);\n    free(c->contents); "
    return once(t, old, both("    close_ordered_text(&c->keys); close_ordered_text(&c->handles); check_close(&c->contents);\n    ", old))

def main():
    source, fragment, out = sys.argv[1:4]
    name = sys.argv[4] if len(sys.argv) > 4 else None
    t = Path(source).read_text(encoding="utf-8")
    today = bool(name) and name.startswith("today:")
    if not today: t = integrate(t, Path(fragment).read_text(encoding="utf-8"))
    if name:
        for old, new in mutants.EDITS[name.removeprefix("today:")]: t = once(t, old, new)
    Path(out).write_text(t, encoding="utf-8")
if __name__ == "__main__": main()
