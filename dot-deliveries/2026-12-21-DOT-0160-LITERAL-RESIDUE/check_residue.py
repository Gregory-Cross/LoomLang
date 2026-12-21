"""Bounded desk interpretation of pinned Reader.Make/read_bytes and a table oracle.
No repository code, files, system faults, host timer assumptions or compiler state.
The only generated inputs are the frozen ASCII/FF fixture product.
"""
import argparse
from collections import Counter
import itertools
import json
from pathlib import Path
import re

PIN = "554bea9417426cbcedfb2d0117e2b274058d5a66"
LIMIT = dict(source_bytes=128, tokens_including_eof=48, natural_attempts=8)
CHOICES = (0, 7, 8)
SUFFIXES = (b"]", b"", b",]", b" 9]", b"] @", b"] 01", b"] \xff", b"] def g[y]=tuple[9,]")
SUFFIX_NAMES = ("closed", "eof", "trailing_comma", "bad_lookahead", "at", "leading_zero", "ff", "late_trailing_comma")
EXTRA = b"def h[z]=tuple[9,8,7,0]"
MODS = ("intern_during_validation", "rollback_on_syntax", "one_call_per_content",
        "intern_offending_lookahead", "skip_reread_after_tool", "leak_wrapper")
RX = re.compile(rb"[ \t\r\n]+|[A-Za-z_][A-Za-z_0-9]*|[0-9]+|[\[\],=]")
EOF = None


class Stop(Exception):
    def __init__(self, summary):
        self.summary = summary


def point(pos):
    # Every fixture is one line and ASCII if valid, with only trailing invalid FF.
    return [pos, 1, pos + 1]


def refusal(phase, code, pos, facts):
    return [phase, code, point(pos), facts]


def success(program, end):
    return ["parse", "success", None, {"definitions": program, "eof": point(end)}]


def memory(phase):
    return [phase, "tool.host_memory", None, {"phase": phase}]


def syntax(tok, expected):
    return refusal("parse", "read.syntax", tok[1],
                   {"expected": expected, "actual": ["end"] if tok[0] is EOF else ["token", tok[0]]})


def scan(data):
    """Only called after strict decoding. Lex using maximal ASCII byte runs."""
    i = n = 0
    while i < len(data):
        m = RX.match(data, i)
        if not m:
            raise Stop(refusal("tokenize", "read.character", i, {"codepoint": data[i]}))
        raw = m[0]
        end = m.end()
        if raw[:1] == b"0" and len(raw) > 1:
            raise Stop(refusal("tokenize", "read.noncanonical_natural", i,
                               {"digits": raw.decode("ascii")}))
        if not raw[:1].isspace():
            n += 1
            if n >= LIMIT["tokens_including_eof"]:
                raise ValueError("CAPPED tokens")
            yield [raw.decode("ascii"), i, end]
        i = end
    yield [EOF, len(data), len(data)]


def interp(data, initial=(), cut=0, mutation=None):
    if len(data) > LIMIT["source_bytes"]:
        raise ValueError("CAPPED source length")
    if len(data) > 1048576:
        raise AssertionError("Default source cap would refuse first")
    store = set(initial)
    events, tokens = [], []
    reached = False
    consumed, look, parsed = 0, None, False
    decoding = "complete"
    validation = "not_reached"
    def natural(tok, phase, fetched):
        nonlocal reached
        value = int(tok[0])
        if len(events) >= LIMIT["natural_attempts"]:
            raise ValueError("CAPPED natural attempts")
        fault = bool(cut and len(events)+1 == cut)
        new = not fault and value not in store
        # Callback attempt from the counting wrapper, ordinal implicit in list.
        events.append([value, tok[1], phase, None if fetched is None else fetched[:2],
                       not fault, new])
        if fault:
            reached = True
            raise Stop(memory(phase))
        store.add(value)
        return value
    try:
        try:
            data.decode("utf-8", errors="strict")
        except UnicodeDecodeError as e:
            decoding = "failed"
            raise Stop(refusal("decode", "read.encoding", e.start, {})) from None
        validation = "failed"
        for tok in scan(data):
            tokens.append(tok)
            if mutation == "intern_during_validation" and tok[0] and tok[0].isdigit():
                natural(tok, "tokenize", None)
        validation = "complete"
        parsed = True
        replay = iter(scan(data))
        look = next(replay)
        memo = {}
        def take():
            nonlocal consumed, look
            h = look
            look = next(replay)  # fetch lookahead before forwarding each literal
            consumed += 1
            return h
        def expect(raw):
            if look[0] != raw:
                raise Stop(syntax(look, raw))
            return take()
        def word(expected):
            if look[0] is None or look[0][0] in "[],=0123456789":
                raise Stop(syntax(look, expected))
            return take()
        def expr(expect_name):
            raw = look[0]
            if raw and raw.isdigit():
                tok = take()
                if mutation != "one_call_per_content" or raw not in memo:
                    memo[raw] = natural(tok, "parse", look)
                return ["literal", raw, memo[raw], tok[1:]]
            if raw is None or raw in ("[", "]", ",", "="):
                raise Stop(syntax(look, expect_name))
            tok = word("word")
            if look[0] != "[":
                return ["reference", tok[0], tok[1:]]
            take()
            args = []
            if look[0] != "]":
                args.append(expr("expression or ]"))
                while look[0] == ",":
                    take()
                    args.append(expr("expression"))
                if look[0] != "]":
                    if mutation == "intern_offending_lookahead" and look[0] and look[0].isdigit():
                        natural(look, "parse", look)  # intentionally wrong, never consume
                    raise Stop(syntax(look, ", or ]"))
            close = take()
            return ["apply", tok[0], args, [tok[1], close[2]], tok[1:]]
        defs = []
        while look[0] is not EOF:
            begin = expect("def")
            name = word("word")
            expect("[")
            params = []
            if look[0] != "]":
                params.append(word("word or ]"))
                while look[0] == ",":
                    take()
                    params.append(word("word"))
                if look[0] != "]":
                    raise Stop(syntax(look, ", or ]"))
            expect("]")
            expect("=")
            body = expr("expression")
            end = body[-2][1] if body[0] == "apply" else body[-1][1]
            defs.append([name, params, body, [begin[1], end]])
        term = success(defs, len(data))
    except Stop as e:
        term = e.summary
        if mutation == "rollback_on_syntax" and term[1] == "read.syntax":
            store = set(initial)
    return [decoding, validation, tokens, events, [consumed, look] if parsed else None, term,
            sorted(store), reached]


# Independent hand table: tuple entries are exact (spelling, byte start, byte end).
# Record the token prefix emitted by validation for each terminal suffix.
TOK_PFX = (("def",0,3),("f",4,5),("[",5,6),("x",6,7),("]",7,8),("=",8,9),
           ("tuple",9,14),("[",14,15))
SECOND = (("def",22,25),("g",26,27),("[",27,28),("y",28,29),("]",29,30),("=",30,31),
          ("tuple",31,36),("[",36,37),("9",37,38),(",",38,39),("]",39,40))
TABLE = (
    (21, (("]",20,21),), 14, None, None),
    (20, (), 13, ", or ]", None),
    (22, ((",",20,21),("]",21,22)), 14, "expression", "]"),
    (23, (("9",21,22),("]",22,23)), 13, ", or ]", "9"),
    (23, (("]",20,21),), None, "read.character", 64),
    (24, (("]",20,21),), None, "read.noncanonical_natural", "01"),
    (23, (), None, "read.encoding", None),
    (40, (("]",20,21),) + SECOND, 24, "expression", "]"),
)
CALL_LAYOUT = (
    ((15,",",16),(17,",",18),(19,"]",20)),
    ((15,",",16),(17,",",18),(19,None,20)),
    ((15,",",16),(17,",",18),(19,",",20)),
    ((15,",",16),(17,",",18),(19,"9",21)),
    (), (), (),
    ((15,",",16),(17,",",18),(19,"]",20),(37,",",38)),
)


def projected_definition(name, param, seq, end):
    # Dedicated formulas for generated one-definition successes and rereads.
    return [[name,4,5], [[param,6,7]],
            ["apply","tuple",[["literal",str(v),v,[15+2*i,16+2*i]] for i,v in enumerate(seq)],
             [9,end], [9,14]], [0,end]]


def hand(first_choice, i, cut):
    a,b,c = first_choice
    end, suffix_tokens, nconsumed, error, detail = TABLE[i]
    data = f"def f[x]=tuple[{a},{b},{c}".encode("ascii") + SUFFIXES[i]
    assert len(data) == end
    if i == 6:
        return ["failed","not_reached",[],[],None, ["decode","read.encoding",[22,1,23],{}],[],False]
    pfx = TOK_PFX + ((str(a),15,16),(",",16,17),(str(b),17,18),(",",18,19),(str(c),19,20))
    lex = [list(tok) for tok in pfx + suffix_tokens]
    if i == 4:
        return ["complete","failed",lex,[],None, ["tokenize","read.character",[22,1,23],{"codepoint":64}],[],False]
    if i == 5:
        return ["complete","failed",lex,[],None, ["tokenize","read.noncanonical_natural",[22,1,23],{"digits":"01"}],[],False]
    lex += [[None,end,end]]
    calls = [(v, p, l, u) for v,(p,l,u) in zip((a,b,c,9), CALL_LAYOUT[i])]
    k = cut if 0 < cut <= len(calls) else 0
    stop = k or len(calls)
    record = []
    for idx,(v,p,l,u) in enumerate(calls[:stop], 1):
        forwarded = idx != k
        record.append([v,p,"parse",[l,u],forwarded,forwarded and v not in [x[0] for x in calls[:idx-1]]])
    residue = sorted({r[0] for r in record if r[4]})
    if k:
        nconsumed = (9,11,13,23)[k-1]
        term = ["parse","tool.host_memory",None,{"phase":"parse"}]
    elif error:
        term = ["parse","read.syntax",[lex[nconsumed][1],1,lex[nconsumed][1]+1],
                {"expected":error,"actual":["end"] if detail is None else ["token",detail]}]
    else:
        term = ["parse","success",None,{"definitions":[projected_definition("f","x",(a,b,c),21)],
                "eof":[21,1,22]}]
    return ["complete","complete",lex,record,[nconsumed,lex[nconsumed]],term,residue,bool(k)]


def hand_reread(initial):
    values = (9,8,7,0)
    tokens = [list(t) for t in TOK_PFX]
    tokens[1][0] = "h"
    tokens[3][0] = "z"
    for j,v in enumerate(values):
        tokens += [[str(v),15+2*j,16+2*j], ["," if j < 3 else "]",16+2*j,17+2*j]]
    tokens += [[None,23,23]]
    chron = [[v,15+2*j,"parse",["," if j < 3 else "]",16+2*j],True,v not in initial]
             for j,v in enumerate(values)]
    return ["complete", "complete", tokens, chron, [16,tokens[16]],
            ["parse","success",None,{"definitions":[projected_definition("h","z",values,23)],"eof":[23,1,24]}],
            sorted(values), False]


def compact(trace):
    return trace[3:]


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--write", type=Path)
    mode.add_argument("--verify", type=Path)
    args = parser.parse_args()
    sources, rows = [], []
    reruns = {}
    counts, terminal, mut = Counter(), Counter(), {m:Counter() for m in MODS}
    witnesses, controls = {}, {}
    max_len=max_tokens=max_calls=altered_calls=0
    hf = hand_reread(())
    def witness(name, data, i, cut, first, same, fresh, extra=None):
        ranking = len(data), data, cut
        if name not in witnesses or ranking < witnesses[name][0]:
            witnesses[name] = ranking, {
                "source_hex":data.hex(),"source_repr":repr(data),"suffix":SUFFIX_NAMES[i],
                "scheduled_cut":cut,"first":compact(first),"same":compact(same),"fresh":compact(fresh),
                "detail":extra,
            }
    for digits in itertools.product(CHOICES, repeat=3):
        a,b,c = digits
        for i,suffix in enumerate(SUFFIXES):
            data = f"def f[x]=tuple[{a},{b},{c}".encode("ascii") + suffix
            row_id = len(sources)
            max_len = max(max_len,len(EXTRA),len(data))
            for cut in range(5):
                first = interp(data, cut=cut)
                h1 = hand(digits,i,cut)
                if first != h1:
                    raise AssertionError((data,cut,"first",first,h1))
                if not cut:
                    sources.append([row_id, list(digits), SUFFIX_NAMES[i], data.hex(), *first[:3]])
                residue = tuple(first[6])
                same = interp(EXTRA, initial=residue)
                fr = interp(EXTRA)  # a separately initialised store for every labelled cell
                hs = hand_reread(residue)
                if same != hs or fr != hf or same[5] != fr[5]:
                    raise AssertionError((data,cut,"reread",same,hs,fr))
                key = "".join(str(v) for v in residue) or "-"
                assert key not in reruns or reruns[key] == same
                reruns[key] = same
                rows.append([row_id,cut,compact(first),key,"-"])
                max_tokens=max(max_tokens,len(first[2]),len(same[2]),len(fr[2]))
                max_calls=max(max_calls,len(first[3]),len(same[3]),len(fr[3]))
                counts["baseline" if not cut else "scheduled"] += 1
                if cut:
                    counts["cut_reached" if first[7] else "cut_not_reached"] += 1
                terminal[first[5][1]] += 1
                counts["first_attempts"] += len(first[3])
                counts["first_forwarded"] += sum(e[4] for e in first[3])
                counts["first_insertions"] += sum(e[5] for e in first[3])
                counts["same_attempts"] += len(same[3])
                counts["fresh_attempts"] += len(fr[3])
                counts["same_insertions"] += sum(e[5] for e in same[3])
                counts["fresh_insertions"] += sum(e[5] for e in fr[3])
                counts["same_and_fresh_exact_ast"] += same[5] == fr[5]
                if i == 3 and not cut:
                    witness("numeric_lookahead_loaded_but_not_converted",data,i,cut,first,same,fr)
                if i == 7 and not cut:
                    witness("late_definition_inserts_9_but_program_refused",data,i,cut,first,same,fr)
                if i in (4,5,6) and not cut:
                    witness(SUFFIX_NAMES[i]+"_prepass_refuses_before_any_call",data,i,cut,first,same,fr)
                if first[5][1] == "read.syntax" and residue:
                    witness("syntax_refusal_with_residue",data,i,cut,first,same,fr)
                if first[7] and residue:
                    witness("tool_fault_retains_prior_insertion",data,i,cut,first,same,fr)
                if first[7] and not residue:
                    witness("attempted_not_forwarded_or_inserted",data,i,cut,first,same,fr)
                if cut and not first[7]:
                    witness("scheduled_cut_not_reached",data,i,cut,first,same,fr)
                if not cut and i == 0 and len(residue)==1:
                    witness("three_occurrences_one_inserted_natural",data,i,cut,first,same,fr)
                for m in MODS:
                    other = interp(data,cut=cut,mutation=m)
                    if m=="skip_reread_after_tool" and other[5][1]=="tool.host_memory":
                        os=of=None
                    else:
                        os = interp(EXTRA,initial=other[6],cut=(cut if m=="leak_wrapper" else 0),mutation=m)
                        of = interp(EXTRA,mutation=m)
                    altered_calls=max(altered_calls,*(len(t[3]) for t in (other,os,of) if t is not None))
                    # Public comparison only selected Reader results plus returned logical AST.
                    full=(other,os,of)!=(first,same,fr)
                    pub=(other[5],os[5] if os else None,of[5] if of else None)!=(first[5],same[5],fr[5])
                    mut[m]["compared"]+=1
                    mut[m]["public_diff"]+=pub
                    mut[m]["internal_only_diff"]+=full and not pub
                    mut[m]["unchanged"]+=not full
                    if full:
                        keyw=(len(data),data,cut)
                        if m not in controls or keyw < controls[m][0]:
                            controls[m]=(keyw,{"source_hex":data.hex(),"source_repr":repr(data),
                                  "source_id":row_id,"suffix":SUFFIX_NAMES[i],"cut":cut,
                                  "public_diff":pub,"observed":list(map(compact,(first,same,fr))),
                                  "changed":[compact(z) if z is not None else None for z in (other,os,of)]})
    expectations = dict(baseline=216, scheduled=864, cut_reached=432, cut_not_reached=432,
                        first_attempts=1674, first_forwarded=1242, first_insertions=957,
                        same_attempts=4320, fresh_attempts=4320, same_insertions=3363,
                        fresh_insertions=4320, same_and_fresh_exact_ast=1080)
    assert len(sources)==216 and len(rows)==1080 and counts==expectations
    assert terminal=={"success":54,"read.syntax":189,"read.encoding":135,"read.character":135,
                      "read.noncanonical_natural":135,"tool.host_memory":432}
    assert len(controls)==len(MODS) and all(x["internal_only_diff"]+x["public_diff"] for x in mut.values())
    assert len(reruns)==15 # a retained 9 requires all three earlier calls
    out = {"version":"loom-reader-residue-desk-1","pin":PIN,"limits":LIMIT,
           "lens":"Reader.Make.read_bytes source-derived desk experiment; not native or real fault injection.",
           "schema":{
             "sources":["id","digits","suffix","exact_hex","decode","token_validation","validation_tokens"],
             "tokens":["spelling_or_null_EOF","start_offset","exclusive_end_offset"],
             "rows":["source_id","scheduled_cut_0_is_baseline","first_trace","same_reread_id","fresh_reread_id"],
             "first_trace":["attempts","parser_cursor","terminal","retained_numbers","cut_reached"],
             "reread_trace":["decode","token_validation","validation_tokens", "attempts","parser_cursor",
                             "terminal","retained_numbers","cut_reached"],
             "parser_cursor":["number_of_tokens_taken","fetched_not_yet_taken"],
             "attempts":["value","literal_start_offset","phase","fetched_lookahead_spelling_and_start_or_null",
                         "forwarded_and_returned","new_insertion"],
             "terminal":["phase","code","public_position_or_null","facts"],
             "position":["zero_based_byte_offset","one_based_line","one_based_column"],
             "value_counts":"natural contents only; add one for builtin none to obtain host store inventory.",
             "validation_tokens":"Completed prepass prefix; for a fault its suffix is not emitted. EOF counts as one token.",
             "rereads":"Dictionary indexed by unique sorted starting natural contents (- for empty); expands both traces per row."
           },
           "counts":dict(counts),"first_terminal_counts":dict(terminal),
           "observed_caps":{"bytes":max_len,"tokens":max_tokens,"natural_attempts":max_calls,"altered_natural_attempts":altered_calls},
           "reread_hex":EXTRA.hex(),"sources":sources,"rereads":reruns,"rows":rows,
           "witnesses":{k:v[1] for k,v in witnesses.items()},
           "mutations":mut,"minimal_mutant_witnesses":{k:v[1] for k,v in controls.items()}}
    b=(json.dumps(out,ensure_ascii=True,separators=(",",":"))+"\n").encode("ascii")
    if args.write:
        args.write.write_bytes(b)
    if args.verify and args.verify.read_bytes()!=b:
        raise AssertionError("Replay differs from RESIDUE.json")
    print(json.dumps({"sources":len(sources), "experiments":len(rows),"reread_types":len(reruns),
                      "counts":counts,"outcomes":terminal,"caps":out["observed_caps"],
                      "mutations":mut,"output_bytes":len(b)},sort_keys=True))


if __name__=="__main__":
    main()
