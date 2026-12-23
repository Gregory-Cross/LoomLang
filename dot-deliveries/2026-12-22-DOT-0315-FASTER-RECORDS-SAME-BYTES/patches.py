"""Frozen healthy serializer optimization candidates; no fault injection."""
import pathlib,difflib,sys,re
P=pathlib.Path
def once(s,x,y):
    assert s.count(x)==1,x
    return s.replace(x,y)
def clean(s):
    x='    for (const unsigned char *p = (const unsigned char *)s; *p; ++p) {'
    block=r'''    /* Fast path: unchanged JSON escaping bytes for clean strings. */
    const unsigned char *first = (const unsigned char *)s;
    const unsigned char *end = first;
    while (*end >= 32 && *end != '"' && *end != '\\') ++end;
    if (!*end) {
        append(l, s, (size_t)(end - first));
        PUT_QUOTE
        return;
    }
'''
    block=block.replace("        PUT_QUOTE", "    "+s[s.index("    put(l, ",s.index("static void string")):s.index("\n",s.index("    put(l, ",s.index("static void string")))])
    return once(s,x,block+x)
def literal(s):
    # Only actual P("single string literal") token occurrences; the C source
    # is checked by a token audit below, not a broad textual replacement.
    tokens=list(re.finditer(r'/\*.*?\*/|//[^\n]*|"(?:[^"\\]|\\.)*"|\'(?:[^\'\\]|\\.)*\'|[A-Za-z_]\w*|[^\s]',s,re.S))
    cuts=[]
    for i,t in enumerate(tokens[:-3]):
        if t.group()=='P' and tokens[i+1].group()=='(' and tokens[i+2].group().startswith('"') and tokens[i+3].group()==')':
            cuts.append((t.start(),t.end()))
    assert len(cuts)>100
    for a,b in reversed(cuts): s=s[:a]+'LIT'+s[b:]
    return once(s,'#define P(x) put(l,(x))','#define P(x) put(l,(x))\n#define LIT(x) append(l,(x),sizeof(x)-1)')
def balance(s):
    s=once(s,'    char *t=malloc(length+1);','    char local[128];\n    char *t=length<sizeof local?local:malloc(length+1);')
    return once(s,'    put(l,t+j); free(t);','    put(l,t+j); if (t!=local) free(t);')
FUN={'baseline':lambda s:s,'clean':clean,'literal':literal,'balance':balance,'combined':lambda s:balance(literal(clean(s)))}
def transform(name):
    return lambda b:FUN[name](b.decode('utf8')).encode('utf8')
if __name__=='__main__':
    old=P(sys.argv[1]).read_text()
    dst=P(sys.argv[2]);dst.mkdir(exist_ok=True)
    for n in ('clean','literal','balance','combined'):
        new=FUN[n](old)
        diff=''.join(difflib.unified_diff(old.splitlines(True), new.splitlines(True),'a/compiler/m2/runtime/a1_records.c','b/compiler/m2/runtime/a1_records.c'))
        (dst/(n+'.patch')).write_text(diff)
