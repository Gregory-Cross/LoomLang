#!/usr/bin/env python3
"""Bounded byte-only Loom observer audit. Does not evaluate or import the subject."""
import argparse
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
import tokenize

PIN = '554bea9417426cbcedfb2d0117e2b274058d5a66'
LIMITS = {'edits': 24, 'variants': 150, 'virtual_module_bytes': 2 * 1024 * 1024}
SUBJECTS = ('value.ml', 'meter.ml', 'eval.ml', 'natural.ml', 'run_record.ml')
HARNESS = 'compiler/boundary_checks.py'
PROBES = tuple('compiler/fixtures/boundaries/' + x for x in
               ('eval_observer.ml', 'protocol_probe.ml', 'value_counts.ml'))

@dataclass(frozen=True)
class Edit:
    id: str
    mod: str
    line: int
    col: int
    hfirst: int
    hlast: int
    old: bytes
    new: bytes

# Independent manual table keyed by original byte interval, not the first match
# of an anchor. Line and column are 1-based, columns count bytes, not UTF-8 codepoints.
NEW_DECIMAL = b'\n'.join((
    b'',
    b'  Option.iter (fun path ->',
    b'    let stream = open_out_gen [Open_creat; Open_append; Open_binary] 0o600 path in',
    b'    Fun.protect ~finally:(fun () -> close_out stream)',
    b'      (fun () -> Printf.fprintf stream "%d' + bytes([92]) + b'n" (String.length text)))',
    b'    (Sys.getenv_opt "LOOM_TEST_DECIMAL_SIZES");',
))
V, M, E, N, R = SUBJECTS
EDITS = (
    Edit('V1', V, 63, 3, 32, 33, b'let rec visit a b pending =',
         b'let rec visit a b pending =\n    incr Visit_counter.count;'),
    Edit('V2', V, 113, 3, 34, 35, b'let natural n = intern (Number n)',
         b'let natural n = Eval_observer.test_eval_fault "store.natural" "input"; intern (Number n)'),
    Edit('V3', V, 114, 3, 36, 37, b'let tuple fields = intern (Fields (Array.copy fields))',
         b'let tuple fields = Eval_observer.test_eval_fault "store.tuple" "tuple"; intern (Fields (Array.copy fields))'),
    Edit('M1', M, 81, 1, 39, 40, b'let structural event =',
         b'let structural event =\n  if event = Entry then Eval_observer.test_eval_fault "entry.invoice" "entry";\n '),
    Edit('E1', E, 72, 41, 42, 42, b'List.rev reversed_values',
         b'Eval_observer.rev reversed_values'),
    Edit('N1', N, 65, 1, 44, 50, b'let of_decimal text =',
         b'let of_decimal text =' + NEW_DECIMAL),
    Edit('R1', R, 127, 1, 54, 56, b'exception Value_limit',
         b'exception Value_limit\nlet test_graph_limit_site : (string -> unit) ref = ref (fun _ -> ())\n'
         b'let hit site = (!test_graph_limit_site) site; raise Value_limit'),
    Edit('R2', R, 141, 5, 57, 57, b'let count () =',
         b'let site = ref "root" in\n    let count () ='),
    Edit('R3', R, 141, 43, 58, 58, b'then raise Value_limit else incr minimum',
         b'then hit !site else incr minimum'),
    Edit('R4', R, 143, 7, 59, 60, b'if Seen.mem seen v then resume stack\n      else begin',
         b'if Seen.mem seen v then resume stack\n      else begin\n'
         b'        site := (if !minimum = 0 then "root" else "child");'),
    Edit('R5', R, 154, 7, 61, 61, b'| (v, i, width) :: rest ->',
         b'| (v, i, width) :: rest ->\n          site := "edge";'),
    Edit('R6', R, 162, 62, 62, 63, b'then raise Value_limit;\n      Buffer.add_string',
         b'then begin (!test_graph_limit_site) "emit"; raise Value_limit end;\n      Buffer.add_string'),
)

def fail(explanation):
    raise ValueError(explanation)

def ensure(condition, explanation):
    if not condition:
        fail(explanation)

def sha(data):
    return sha256(data).hexdigest()

def span_position(data, i):
    return [1 + data[:i].count(b'\n'), i - data.rfind(b'\n', 0, i)]

def checked_bytes(data):
    ensure(len(data) <= LIMITS['virtual_module_bytes'], 'CAPPED virtual module bytes')
    return data

def literal(tok):
    """Decode only the Python literal forms actually present in the two defs."""
    p, v = re.fullmatch(r"""([b]?)((?:'{3}|"{3}|'|").*)""", tok, re.S).groups()
    q = v[:3] if v.startswith(('"""', "'''")) else v[0]
    ensure(v.endswith(q) and len(v) >= 2 * len(q), 'literal close')
    s = v[len(q):-len(q)]
    s = re.sub(r'\\(.)', lambda x: {'n':'\n', '\\':'\\'}[x[1]], s)
    return s.encode('ascii') if p else s

def lexer_lines(source):
    # Deliberately select only these two named definition blocks.
    l, r = source.split(b'\ndef replace_once(', 1)
    del l
    r, tail = r.split(b'\ndef build_probes(', 1)
    del tail
    text = b'def replace_once(' + r
    pending = []
    drop = {tokenize.ENCODING, tokenize.INDENT, tokenize.DEDENT, tokenize.NL,
            tokenize.COMMENT, tokenize.ENDMARKER}
    for tok in tokenize.tokenize(BytesIO(text).readline):
        if tok.type == tokenize.NEWLINE:
            if pending:
                yield pending
            pending = []
        elif tok.type not in drop:
            pending.append(tok.string)
    ensure(not pending, 'unterminated statement')

def extract(data):
    stream = list(lexer_lines(data))
    # Tokenize in 3.12 splits an f-string; 3.11 gives one STRING. Only
    # these exact literal characters are accepted, and nothing is evaluated.
    stream[2] = stream[2][:3] + [''.join(stream[2][3:-1]), stream[2][-1]]
    ensure(stream[:5] == [
        ['def','replace_once','(','data',',','site',',','replacement',')',':'],
        ['if','data','.','count','(','site',')','!=','1',':'],
        ['raise', 'ValueError','(','f"observer site changed: {site!r}"',')'],
        ['return','data','.','replace','(','site',',','replacement',')'],
        ['def','observed_source','(','name',',','data',')',':']
    ], 'unexpected replace_once or observed_source header')
    ensure(len(stream[5]) == 1 and stream[5][0].startswith('"""'), 'missing observed_source doc')
    module = None
    site = None
    result = []
    ensure(stream[-1] == ['return','data'], 'unexpected final return')
    for row in stream[6:-1]:
        if row[:3] == ['if','name','==']:
            ensure(len(row) == 5 and row[4] == ':', 'bad branch')
            module = literal(row[3])
            ensure(module in SUBJECTS, 'unknown module')
            site = None
        elif row[:2] == ['site','=']:
            ensure(len(row) == 3, 'bad site definition')
            site = literal(row[2])
        else:
            ensure(module is not None, 'replace outside branch')
            if row[:2] == ['data','=']:
                row = row[2:]
            elif row[0] == 'return':
                ensure(module == N, 'unexpected early return')
                row = row[1:]
            else:
                fail('unknown statement')
            ensure(row[:4] == ['replace_once','(','data',','] and row[5] == ',' and row[-1] == ')', 'replace syntax')
            anchor = site if row[4] == 'site' else literal(row[4])
            rhs = row[6:-1]
            if len(rhs) == 3 and rhs[:2] == ['site','+']:
                new = site + literal(rhs[2])
            else:
                ensure(len(rhs) == 1, 'unsupported replacement expression')
                new = literal(rhs[0])
            ensure(isinstance(anchor, bytes) and anchor and isinstance(new, bytes), 'not nonempty byte anchor')
            result.append((module, anchor, new))
    return result

def original_intervals(data, edits):
    lines = data.splitlines(keepends=True)
    starts = [0]
    for line in lines:
        starts.append(starts[-1] + len(line))
    intervals = {}
    for e in edits:
        i = starts[e.line - 1] + e.col - 1
        j = i + len(e.old)
        ensure(data[i:j] == e.old, f'manual interval mismatch {e.id}')
        intervals[e.id] = (i,)
    return intervals

def scan(data, pattern):
    # Nonoverlapping positions, as in count().
    out, pos = [], 0
    while True:
        pos = data.find(pattern, pos)
        if pos == -1:
            return out
        out.append(pos)
        pos += len(pattern)

def sequential(data, edits, text_table):
    """Written byte model. No lexer or parser is applied to the altered modules."""
    trace = []
    for e in edits:
        old, new = text_table[e.id]
        count = data.count(old)
        locations = scan(data, old)
        ensure(len(locations) == count, 'scan versus count mismatch')
        row = {'id':e.id, 'match_count':count, 'current_offsets':locations,
               'current_byte_length_before':len(data), 'replaced':count == 1}
        trace.append(row)
        if count != 1:
            break
        data = checked_bytes(data.replace(old,new))
        row['current_byte_length_after'] = len(data)
    return data, trace

def copy_intervals(data, edits, planned):
    """Independent original intervals, simulate live offsets, then splice right-to-left."""
    offset_ledger, chosen = [], []
    for e in edits:
        def translate(i):
            return i + sum(len(prev.new)-len(prev.old) for p, prev in chosen if p < i)
        positions = sorted(planned[e.id])
        offset_ledger.append((e.id, len(positions), [translate(i) for i in positions]))
        if len(positions) != 1:
            break
        i = positions[0]
        ensure(data[i:i+len(e.old)] == e.old, 'contradictory planned occurrence')
        chosen.append((i, e))
    chosen.sort()
    ensure(all(i+len(e.old) <= j for (i,e),(j,_) in zip(chosen, chosen[1:])), 'planned overlaps')
    result = data
    for i,e in reversed(chosen):
        result = checked_bytes(result[:i] + e.new + result[i+len(e.old):])
    new_positions, delta = [], 0
    for i,e in chosen:
        new_positions.append((i+delta,e))
        delta += len(e.new)-len(e.old)
    back = result
    for i,e in reversed(new_positions):
        ensure(back[i:i+len(e.new)] == e.new, 'inverse mismatch at new site')
        back = checked_bytes(back[:i] + e.old + back[i+len(e.new):])
    ensure(back == data, 'inverse did not recover input exactly')
    return result, offset_ledger

def desk_pair(data, edits, table, planned):
    actual, events = sequential(checked_bytes(data), edits, table)
    expected, positions = copy_intervals(data, edits, planned)
    actual_positions = [(a['id'],a['match_count'],a['current_offsets']) for a in events]
    ensure(positions == actual_positions, f'offset/count disagreement: {positions!r}, {actual_positions!r}')
    ensure(actual == expected, 'right-to-left versus written byte model mismatch')
    return events, sha(actual), len(actual)

def mutated(data, mods, intervals):
    """Compose fixed-interval edits; comment relocation is just an inert byte specimen."""
    selected = {e.id:kind for e,kind in mods}
    entries = sorted((intervals[e.id][0],e,kind) for e,kind in mods)
    prefix = b''
    if any(kind == 'comment-only' for _,_,kind in entries):
        ensure(len(entries) == 1, 'only single relocation')
        e = entries[0][1]
        ensure(b'(*' not in e.old and b'*)' not in e.old, 'comment delimiters in anchor')
        prefix = b'(*\n' + e.old + b'\n*)\n'
    parts = [prefix]
    cursor = 0
    steps = []
    new_locations = {}
    delta = len(prefix)
    for i,e,kind in entries:
        j = i + len(e.old)
        start = i + delta
        if kind in ('remove','comment-only'):
            changed = b''
            new_locations[e.id] = (3,) if kind == 'comment-only' else ()
        elif kind == 'duplicate':
            changed = e.old + b'\n' + e.old
            new_locations[e.id] = (start,start+len(e.old)+1)
        elif kind == 'one-byte':
            changed = bytes([e.old[0] ^ 1]) + e.old[1:]
            new_locations[e.id] = ()
        else:
            fail('unknown variation')
        parts.extend((data[cursor:i], changed))
        cursor = j
        delta += len(changed)-len(e.old)
        steps.append((j,len(changed)-len(e.old)))
    parts.append(data[cursor:])
    planned = {}
    for eid,(i,) in intervals.items():
        if eid in selected:
            planned[eid] = new_locations[eid]
        else:
            planned[eid] = (i+len(prefix)+sum(d for cut,d in steps if cut <= i),)
    return checked_bytes(b''.join(parts)), planned

def generate(root, bindings):
    j = json.loads(bindings.read_bytes())
    ensure(j['repository']=='Gregory-Cross/LoomLang' and j['commit']==PIN, 'wrong exact public source pin')
    relevant = {HARNESS, *PROBES, *('compiler/src/' + name for name in SUBJECTS)}
    entries = j['files']
    ensure(len(entries) == len(relevant) and {x['path'] for x in entries} == relevant, 'unexpected inputs')
    buf = {}
    for row in entries:
        data = checked_bytes((root/row['path']).read_bytes())
        ensure(sha(data) == row['sha256'], 'public blob differs: '+row['path'])
        buf[row['path']] = data
    generated = extract(buf[HARNESS])
    ensure(len(EDITS) <= LIMITS['edits'], 'CAPPED edit count')
    ensure(generated == [(e.mod, e.old, e.new) for e in EDITS], 'harness data transcription mismatch')
    table = {e.id:(a,b) for e,(_,a,b) in zip(EDITS,generated)}
    variants, modules, sites = [], [], []
    maximum = max(len(buf['compiler/src/' + name]) for name in SUBJECTS)
    for mod in SUBJECTS:
        data = buf['compiler/src/' + mod]
        edits = [e for e in EDITS if e.mod == mod]
        iv = original_intervals(data, edits)
        logs, digest, final_size = desk_pair(data, edits, table, iv)
        maximum = max(maximum, final_size)
        ensure(all(t['replaced'] for t in logs) and len(edits)==len(logs),'baseline refusal')
        modules.append({'subject':mod, 'original_bytes':len(data), 'original_sha256':sha(data),
                        'edited_bytes':final_size, 'edited_sha256':digest,
                        'original_interval_disjoint':True, 'all_offsets_from_original_bytes':True,
                        'right_to_left':True,'inverse_exact':True,'edit_ids':[e.id for e in edits]})
        for e, log in zip(edits,logs):
            i = iv[e.id][0]
            sites.append({'id':e.id,'subject':mod,'harness_lines':[e.hfirst,e.hlast],
                          'original_half_open':[i,i+len(e.old)],
                          'original_start_line_byte_col':span_position(data,i),
                          'original_last_line_byte_col':span_position(data,i+len(e.old)-1),
                          'anchor_bytes':len(e.old),'replacement_bytes':len(e.new),
                          'anchor_sha256':sha(e.old),'replacement_sha256':sha(e.new),
                          'baseline_offset_before_this_edit':log['current_offsets'][0],
                          'live_length_before':log['current_byte_length_before'],
                          'live_length_after':log['current_byte_length_after']})

        def case(kind, target, order, image, mapping, classification, first, expected_hit=None):
            nonlocal maximum
            steps,h,n = desk_pair(image,order,table,mapping)
            refused = next((x for x in steps if not x['replaced']),None)
            masked = [e.id for e in order[len(steps):]]
            ensure((refused['id'] if refused else None)==first, 'unexpected first refusal')
            if expected_hit is not None:
                ensure(refused['match_count']==expected_hit, 'unexpected refused hit count')
            if kind == 'adjacent-swap':
                ensure((h,n)==(digest,final_size), 'adjacent swap changed final bytes')
            if kind == 'comment-only':
                ensure(next(x for x in steps if x['id']==target[0])['current_offsets']==[3], 'comment offset')
            if kind == 'two-removals':
                ensure(target[1] in masked, 'later mutation was not masked')
            maximum=max(maximum,len(image),n)
            variants.append({'kind':kind,'subject':mod,'targets':target,'classification':classification,
                             'input_size':len(image), 'input_sha256':sha(image), 'outcome':('refused' if refused else 'accepted'),
                             'first_refusal':first,'withheld_later_steps':masked,'steps':steps,
                             'desk_final_or_last_prefix_size':n,'desk_final_or_last_prefix_sha256':h,
                             'right_to_left_exact':True,'inverse_exact':True})
        for e in edits:
            for kind,count,klass in [('remove',0,'zero-hit'),('duplicate',2,'two-hit'),
                                     ('one-byte',0,'zero-hit'),('comment-only',None,'wrong-site')]:
                image,mapping=mutated(data, [(e,kind)], iv)
                case(kind,[e.id],edits,image,mapping,klass,None if count is None else e.id,count)
        for i,(a,b) in enumerate(zip(edits,edits[1:])):
            swap=edits[:i]+[b,a]+edits[i+2:]
            case('adjacent-swap',[a.id,b.id],swap,data,iv,'same-output',None)
            image,mapping = mutated(data,[(a,'remove'),(b,'remove')],iv)
            case('two-removals',[a.id,b.id],edits,image,mapping,'earlier-mask',a.id,0)

    ensure(len(variants) <= LIMITS['variants'], 'CAPPED variant count')
    summary = dict(Counter(x['classification'] for x in variants))
    smallest = {k:min((x for x in variants if x['classification']==k),
                      key=lambda x:(x['input_size'],x['subject'],x['targets'],x['kind']))
                for k in sorted(summary)}
    report_one = {'pin':PIN,'limits':LIMITS,'max_observed_virtual_bytes':maximum,'modules':modules,
                  'sites':sites,'totals':{'edits':len(sites),'modules':len(modules),'variants':len(variants)},
                  'replay':'Written byte selection equals hand-indexed splicing; every applied prefix inverts to its own input.',
                  'scope':'No changed module persisted, parsed, or executed.'}
    report_two = {'pin':PIN,'totals':summary, 'variant_counts':dict(Counter(x['kind'] for x in variants)),
                  'witness_rule':'Minimize virtual input byte length within each outcome; break ties by subject, target list and variant kind.',
                  'witnesses':smallest,'variants':variants}
    return report_one,report_two

def encode(j):
    return (json.dumps(j, indent=2, ensure_ascii=False, sort_keys=True)+'\n').encode('utf-8')

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--public-root',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--verify',action='store_true')
    args=parser.parse_args()
    first, second=generate(args.public_root,args.output/'INPUT_BINDINGS.json')
    for n,v in [('SITES.json',first),('MUTATIONS.json',second)]:
        p=args.output/n
        result=encode(v)
        if args.verify:
            ensure(p.read_bytes()==result,n+' differs on replay')
        else:
            p.write_bytes(result)
        print(f'{n}: {len(result)} bytes SHA-256 {sha(result)}')
    print(json.dumps({'case_counts':second['totals'],'mutations':second['variant_counts'],
                     'site_counts':first['totals'],'max_observed_virtual_bytes':first['max_observed_virtual_bytes']},
                     sort_keys=True))
if __name__=='__main__':
    main()
