#!/usr/bin/env python3
"""Bounded mathematical construction vs. independent Reader/Checker desk machines.

Only the stated ASCII panel and its synthetic edits are modeled.
No implementation is imported or executed. The live frames here are logical.
"""
import argparse
from collections import Counter, deque
import hashlib
import json
from pathlib import Path
import re
from typing import NamedTuple

PIN = '554bea9417426cbcedfb2d0117e2b274058d5a66'
DEPTHS = (0, 1, 2, 7, 31, 128, 129, 512)
SHIFTS = (0, 1, 2)
LABEL_CAP, NODE_CAP, STEP_CAP = 3000, 4096, 50000
PREFIX = b'def main[x]='
ADD = b'add[x,1]'
EMPTY = b'tuple[]'
TOKEN = re.compile(rb'[A-Za-z_][A-Za-z_0-9]*|[0-9]+|\[|\]|,|=|[ \n]+')
KEY = ("reader_reverse", "reader_short_close", "reader_drop_prefix", "reader_no_empty",
       "checker_drop_parent", "checker_stuck_index", "checker_reverse",
       "checker_swap_add", "checker_slot_one")


class Cap(Exception):
    pass


class ParseStop(Exception):
    pass


class Node(NamedTuple):
    form: str
    raw: str
    start: int
    end: int
    head_end: int
    children: tuple


class CNode(NamedTuple):
    form: str
    val: object
    start: int
    end: int
    children: tuple


def stable(o):
    return json.dumps(o, sort_keys=True, separators=(',', ':'), ensure_ascii=True,
                      allow_nan=False)


def digest(o):
    return hashlib.sha256(stable(o).encode('ascii')).hexdigest()


def emit(d, s):
    """Construct bytes bottom-up, without parsing or annotating them."""
    b = b'x'
    for j in range(d):
        children = [ADD, EMPTY]
        children.insert((j + s) % 3, b)
        b = b'tuple[' + b','.join(children) + b']'
    return PREFIX + b + b'\n'


def oracle(d, s):
    """Assign positions from interval arithmetic (outer-to-inner, no byte reads).

    Flatten in mathematical preorder, with separate label locations. Numerals,
    binder metadata and heads have their specified lengths, not lexed lengths.
    """
    pending, rows, anchors = [(d, 12, None)], [], {}
    stats = {
        'expression': 1 + 5*d, 'finish': 1 + 5*d,
        'push': 2*d, 'resume': 5*d, 'next': 3*d, 'pop': 2*d,
        'empty': d, 'peak_pending': 0 if d == 0 else d + 1,
        'peak_outstanding_siblings': 0,
    }
    for j in range(d):
        p = (j+s) % 3
        a = int(p == 0)
        stats['peak_outstanding_siblings'] = max(
            2-p+stats['peak_outstanding_siblings'], 3-a)
    while pending:
        level, start, rev_path = pending.pop()
        if level == 0:
            rows.append(('ref','x',start,start+1,start+1,0))
            anchors['seed'] = (start, to_path(rev_path))
        elif level == 'local':
            rows.append(('ref','x',start,start+1,start+1,0))
        elif level == 'natural':
            rows.append(('lit','1',start,start+1,0,0))
        elif level == 'empty':
            rows.append(('apply','tuple',start,start+7,start+5,0))
        elif isinstance(level, tuple):
            _, j = level
            rows.append(('apply','add',start,start+8,start+3,2))
            anchors[j] = (start, to_path(rev_path))
            pending.append(('natural', start+6, (1, rev_path)))
            pending.append(('local', start+4, (0, rev_path)))
        else:
            j = level - 1
            rows.append(('apply','tuple',start,start+1+24*level,start+5,3))
            p = (j+s)%3
            children = [(('add',j),8), ('empty',7)]
            children.insert(p, (j,1+24*j))
            at, frame = start+6, []
            for i, (which, width) in enumerate(children):
                frame.append((which,at,(i,rev_path)))
                at += width+1
            assert at == start+1+24*level
            pending.extend(reversed(frame))
    return rows, anchors, stats


def to_path(link):
    z = []
    while link is not None:
        i, link = link
        z.append(i)
    return tuple(reversed(z))


def fault_pred(anchors, label):
    a, p = anchors[label]
    return {
        'code': 'resolve.unbound_variable' if label == 'seed' else 'resolve.unknown_call',
        'definition_index': 0, 'path': list(p), 'byte': a, 'line': 1, 'column': a+1,
        'facts': {'name': 'missing' if label == 'seed' else 'lost'},
    }


def oracle_reader_view(rows, edit):
    if edit is None:
        yield from rows
        return
    pos, name, delta = edit
    for form, raw, start, end, head_end, arity in rows:
        # Start positions at the selected head stay; its half-open end moves.
        yield (form, name if start == pos else raw,
               start + (delta if start > pos else 0),
               end + (delta if end > pos else 0),
               head_end + (delta if head_end > pos else 0), arity)


def oracle_checked_view(rows):
    for kind, raw, a, b, _, count in rows:
        tag = ({'add':'Add', 'tuple':'Tuple'}[raw] if kind == 'apply'
               else 'Local_slot' if kind == 'ref' else 'Literal')
        value = {'Local_slot':0, 'Literal':1}.get(tag)
        yield tag, value, a, b, count


def tokenize(src):
    """Restricted alphabet; independently scan maximal words and digits."""
    i = 0
    for match in TOKEN.finditer(src):
        a, b = match.span()
        if a != i:
            raise ParseStop(('reader.token', i))
        i = b
        w = match[0]
        if w[0] in (32, 10):
            continue
        if w[:1].isdigit() and w[:1] == b'0' and len(w)>1:
            raise ParseStop(('reader.noncanonical_natural', a))
        yield w, a, b
    if i != len(src):
        raise ParseStop(('reader.token', i))
    yield b'', i, i


def telemetry_arities(src):
    """Arity annotations from lexical brackets to measure Reader siblings.

    This is instrumentation. Only the independent parser decides grammar,
    consumes each argument and constructs node spans. No arity is used to
    direct its acceptance or build its nodes.
    """
    arities, bracket = {}, []
    last = None
    count = 0
    for w, a, b in tokenize(src):
        count += 1
        if w == b'[':
            bracket.append([a, 0, False])
        elif w == b']':
            start, commas, nonempty = bracket.pop()
            arities[start] = commas + 1 if nonempty else 0
        elif w == b',':
            bracket[-1][1] += 1
        if last == b'[' and w != b']':
            bracket[-1][2] = True
        last = w
    return arities, count


class Telemetry:
    __slots__ = ('expression','finish','push','resume','next','pop','empty','pk','sib',
                 'us','resumes','traces','assemble')

    def __init__(self, trace):
        self.expression = self.finish = self.push = self.resume = self.next = 0
        self.pop = self.empty = self.pk = self.sib = self.us = self.assemble = 0
        self.resumes = Counter()
        self.traces = [] if trace else None

    def begin(self, pending, head, new_unselected):
        self.push += 1
        self.us += new_unselected
        self.pk = max(self.pk, pending)
        self.sib = max(self.sib, self.us)
        self.note('push',head,pending)

    def child(self, head,pending):
        self.resume += 1
        self.resumes[head] += 1
        self.note('child_finish',head,pending)

    def another(self,head,pending):
        self.next += 1
        self.us -= 1
        self.note('select_sibling',head,pending)

    def note(self, k, at, pending):
        if self.traces is not None:
            self.traces.append([k,at,pending,self.us])

    def snapshot(self):
        return {
            'expression':self.expression, 'finish':self.finish,'push':self.push,
            'resume':self.resume,'next':self.next,'pop':self.pop,'empty':self.empty,
            'peak_pending':self.pk,'peak_outstanding_siblings':self.sib,
        }


def reader(src, mut=None, trace=False):
    """Source-style `expression`/`finish`; stack of paused heads with rev-prefix."""
    src.decode('ascii')
    arity, first_scan = telemetry_arities(src)
    it = iter(tokenize(src))
    look = next(it)
    read_count = 1
    stats = Telemetry(trace)
    nodes, frames = [], []

    def take():
        nonlocal look, read_count
        ret = look
        look = next(it)
        read_count += 1
        return ret

    def close(head,rev):
        if look[0] != b']':
            raise ParseStop(('read.syntax', look[1]))
        _, close_a, close_b = take()
        raw,a,b = head
        end = close_a if mut == 'reader_short_close' else close_b
        # The actual source converts the reverse prefix back once.
        ch = tuple(rev if mut=='reader_reverse' else reversed(rev))
        return Node('apply',raw.decode('ascii'),a,end,b,ch)

    for w in (b'def',b'main',b'[',b'x',b']',b'='):
        if take()[0] != w:
            raise ParseStop(('read.syntax.header', look[1]))

    expression = True
    done = None
    def_line_end = None
    while True:
        if expression:
            stats.expression += 1
            stats.note('expression',look[1],len(frames))
            w,a,b = take()
            if w.isdigit():
                done = Node('lit',w.decode('ascii'),a,b,0,())
            elif w[:1].isalpha():
                head = (w,a,b)
                if look[0] == b'[':
                    bracket = take()[1]
                    if look[0] == b']':
                        if mut == 'reader_no_empty':
                            raise ParseStop(('read.syntax',look[1]))
                        stats.empty += 1
                        done = close(head,())
                        stats.note('close_empty',a,len(frames))
                    else:
                        frames.append([head,deque()])
                        stats.begin(len(frames),a,arity[bracket]-1)
                        continue
                else:
                    done = Node('ref',w.decode('ascii'),a,b,b,())
            else:
                raise ParseStop(('read.syntax',a))
            expression = False
        else:
            stats.finish += 1
            stats.note('finish',done.start,len(frames))
            if len(nodes) == NODE_CAP:
                raise Cap('Reader node cap')
            ni = len(nodes)
            nodes.append(done)
            if not frames:
                def_line_end = done.end
                break
            head,prev = frames[-1]
            stats.child(head[1],len(frames))
            prev.appendleft(ni)
            if look[0] == b']':
                frames.pop()
                stats.pop += 1
                done = close(head,prev)
                stats.note('close_nonempty',head[1],len(frames))
            elif look[0] == b',':
                take()
                stats.another(head[1],len(frames))
                if mut == 'reader_drop_prefix':
                    frames[-1][1] = deque()
                expression = True
            else:
                raise ParseStop(('read.syntax',look[1]))
    if look[0] != b'':
        raise ParseStop(('read.syntax.def_expected',look[1]))
    assert stats.us == 0
    transitions = first_scan+read_count+stats.expression+stats.finish+4
    if transitions>STEP_CAP:
        raise Cap('Reader transition cap')
    meta = {'name':['main',4,8], 'param':['x',9,10],
            'declaration':[0,def_line_end], 'eof':[look[1],2,1]}
    return nodes,ni,stats,transitions,meta


def checked(nodes, top, mut=None, trace=False):
    """Source-style `visit`/`finish`/`assemble`; linked reversed paths."""
    stats = Telemetry(trace)
    frames, output = [], []
    link = None
    target = top
    visit = True
    assembly = None

    def assemble(node, op, reverse_ids):
        stats.assemble += 1
        stats.note('assemble_'+op,node.start,len(frames))
        if op == 'Tuple' and mut != 'checker_reverse':
            ids = tuple(reversed(reverse_ids))
        elif op == 'Tuple':
            ids = tuple(reverse_ids)
        elif op == 'Add' and mut != 'checker_swap_add':
            right, left = reverse_ids
            ids = (left, right)
        else:
            left, right = reverse_ids
            ids = (left,right)
        return CNode(op,None,node.start,node.end,ids)

    def refusal(node):
        name = node.raw
        return {'code': 'resolve.unbound_variable' if node.form=='ref' else 'resolve.unknown_call',
                 'definition_index':0,'path':list(to_path(link)),
                 'byte':node.start,'line':1,'column':1+node.start,'facts':{'name':name}}

    f = None
    selected_entry = None
    root_id = None
    while True:
        if visit:
            stats.expression += 1
            n = nodes[target]
            stats.note('visit',n.start,len(frames))
            if n.form == 'lit':
                assembly = CNode('Literal',int(n.raw),n.start,n.end,())
            elif n.form == 'ref':
                if n.raw != 'x':
                    f = refusal(n)
                    stats.note('refuse',n.start,len(frames))
                    break
                assembly = CNode('Local_slot',int(mut=='checker_slot_one'),n.start,n.end,())
            else:
                op = {'add':'Add','tuple':'Tuple'}.get(n.raw)
                if op is None:
                    f = refusal(n)
                    stats.note('refuse',n.start,len(frames))
                    break
                if op=='Add' and len(n.children)!=2:
                    f={'code':'resolve.primitive_arity','definition_index':0,
                       'path':list(to_path(link)),'byte':n.start,'line':1,
                       'column':1+n.start,'facts':{'name':'add','expected':'2','actual':str(len(n.children))}}
                    break
                if not n.children:
                    stats.empty += 1
                    assembly = assemble(n,op,())
                else:
                    frames.append([n,op,link,1,1,deque()])
                    stats.begin(len(frames),n.start,len(n.children)-1)
                    target = n.children[0]
                    link = (0,link)
                    continue
            visit = False
        else:
            stats.finish += 1
            stats.note('finish',assembly.start,len(frames))
            if len(output) == NODE_CAP:
                raise Cap('Checker node cap')
            ni = len(output)
            output.append(assembly)
            if not frames:
                selected_entry,root_id = 0,ni
                break
            n,op,parent,next_pos,next_index,reverse_ids = frames[-1]
            stats.child(n.start,len(frames))
            reverse_ids.appendleft(ni)
            if next_pos == len(n.children):
                frames.pop()
                stats.pop += 1
                assembly = assemble(n,op,reverse_ids)
            else:
                stats.another(n.start,len(frames))
                target = n.children[next_pos]
                link = (next_index,None if mut=='checker_drop_parent' else parent)
                frames[-1][3] += 1
                if mut != 'checker_stuck_index':
                    frames[-1][4] += 1
                visit = True
    steps = stats.expression+stats.finish+stats.assemble+5
    if steps>STEP_CAP:
        raise Cap('Checker transition cap')
    return output,root_id,selected_entry,f,stats,steps


def walked(nodes, root, checked_tree=False):
    stack=[root]
    while stack:
        n=nodes[stack.pop()]
        arity=len(n.children)
        if checked_tree:
            yield n.form,n.val,n.start,n.end,arity
        else:
            yield n.form,n.raw,n.start,n.end,n.head_end,arity
        stack.extend(reversed(n.children))


def first_difference(a, b):
    import itertools
    for i, (x,y) in enumerate(itertools.zip_longest(a,b)):
        if x != y:
            return {'preorder_row':i,'expected':x,'actual':y}
    return None


def run_one(d,s,lab,src,rows,anchors,oracle_s,mut=None,trace=False):
    edit = None
    fault = None
    if lab != 'baseline':
        fault = fault_pred(anchors,lab)
        a = fault['byte']
        before, after = ((b'x',b'missing') if lab=='seed' else (b'add',b'lost'))
        assert src[a:a+len(before)] == before
        src = src[:a]+after+src[a+len(before):]
        edit = a,after.decode('ascii'),len(after)-len(before)
    try:
        r, rr, rt, rsteps, meta = reader(src,mut,trace)
    except ParseStop as e:
        return {'difference':{'phase':'Reader','kind':'unexpected_refusal','actual':e.args[0]}}
    rdiff=first_difference(oracle_reader_view(rows,edit),walked(r,rr))
    emeta={'name':['main',4,8],'param':['x',9,10],
           'declaration':[0,len(src)-1],'eof':[len(src),2,1]}
    if rdiff is not None or meta!=emeta:
        return {'difference': {'phase':'Reader','kind':'reader_span_or_order',
                               'detail':rdiff,'meta':meta if meta!=emeta else None},
                'trace':{'Reader':rt.traces} if trace else None}
    if rt.snapshot()!=oracle_s:
        return {'difference':{'phase':'Reader','kind':'logical_metrics',
                              'expected':oracle_s,'actual':rt.snapshot()},
                'trace':{'Reader':rt.traces} if trace else None}
    expected_resumes={r_[2]:r_[5] for r_ in oracle_reader_view(rows,edit) if r_[5]}
    if dict(rt.resumes)!=expected_resumes:
        return {'difference':{'phase':'Reader','kind':'per_parent_resume'},
                'trace':{'Reader':rt.traces} if trace else None}
    c, cr, entry, refusal, ct, csteps = checked(r,rr,mut,trace)
    alltrace={'Reader':rt.traces,'Checker':ct.traces} if trace else None
    if refusal != fault or entry != (0 if fault is None else None):
        return {'difference':{'phase':'Checker','kind':'first_refusal_or_entry',
                              'expected':fault,'actual':refusal,'actual_entry':entry},
                'trace':alltrace}
    if fault is None:
        cdiff=first_difference(oracle_checked_view(rows),walked(c,cr,True))
        if cdiff or ct.snapshot()!=oracle_s or dict(ct.resumes)!=expected_resumes or ct.assemble!=3*d:
            return {'difference':{'phase':'Checker','kind':'checked_form_or_metrics',
                                  'detail':cdiff,'actual_metrics':ct.snapshot()},
                    'trace':alltrace}
    return {'difference':None,'fault':refusal,'bytes':len(src),'nodes':len(r),
            'reader_steps':rsteps,'checker_steps':csteps,
            'reader':rt.snapshot(),'checker':ct.snapshot(),
            'checker_assemble':ct.assemble,'entry':entry,
            'trace':alltrace}


def census():
    table = {}
    chains = {depth:hashlib.sha256() for depth in DEPTHS}
    combined = hashlib.sha256()
    counts = Counter()
    maxima = Counter()
    baselines, minima = [], {}
    n = 0
    max_one = None
    for d in DEPTHS:
        cols=Counter()
        table[str(d)]=cols
        for s in SHIFTS:
            src=emit(d,s)
            rows, anchors, os=oracle(d,s)
            if len(rows)>NODE_CAP:
                raise Cap('Construction node cap')
            assert len(rows)==1+5*d and len(src)==14+24*d
            for lab in ('baseline','seed',*range(d)):
                n+=1
                if n>LABEL_CAP:
                    raise Cap('Label cap')
                x=run_one(d,s,lab,src,rows,anchors,os)
                if x['difference'] is not None:
                    raise AssertionError(stable({'d':d,'s':s,'label':lab,'first':x['difference']}))
                fault=x['fault']
                cat='admitted' if fault is None else fault['code']
                cols[cat]+=1
                cols['reader_syntax_ok']+=1
                cols['reader_nodes']+=len(rows)
                cols['checker_visited']+=x['checker']['expression']
                cols['checker_finished']+=x['checker']['finish']
                cols['checker_assembled']+=x['checker_assemble']
                cols['reader_resumes']+=x['reader']['resume']
                cols['checker_resumes']+=x['checker']['resume']
                counts[cat]+=1
                for k in ('bytes','nodes','reader_steps','checker_steps'):
                    maxima[k]=max(maxima[k],x[k])
                if max_one is None or x['reader_steps']>max_one[-1]:
                    max_one=[d,s,lab,x['reader_steps']]
                record={'d':d,'s':s,'edit':lab,'entry':x['entry'],'first_refusal':fault,
                        'source_sha256':hashlib.sha256(
                            src if lab=='baseline' else
                            src[:fault['byte']]+fault['facts']['name'].encode('ascii')+
                            src[fault['byte']+(1 if lab=='seed' else 3):]).hexdigest()}
                line=(stable(record)+'\n').encode('ascii')
                combined.update(line)
                chains[d].update(line)
                if lab=='baseline':
                    baselines.append({'d':d,'s':s,'bytes':x['bytes'],'nodes':x['nodes'],
                                      'metrics':x['reader'],'checker_assemble':x['checker_assemble'],
                                      'reader_transitions':x['reader_steps'],
                                      'checker_transitions':x['checker_steps'],
                                      'reader_tree_sha256':digest(rows),
                                      'checked_tree_sha256':digest(list(oracle_checked_view(rows)))})
                elif cat not in minima:
                    # One replayable small witness per refusal kind, by label order.
                    minima[cat]={**record,'trace':run_one(d,s,lab,src,rows,anchors,os,trace=True)['trace']}
    return {'count':n,'by_depth':table,'by_outcome':counts,
            'baseline_metrics':baselines,'smallest_faults':minima,
            'on_first_difference':'none',
            'maxima':maxima,'max_reader_label':max_one,
            'stream':{'encoding':'stable compact sorted ASCII JSON + LF per record; see code',
                      'sha256':combined.hexdigest(),
                      'by_depth_sha256':{str(k):v.hexdigest() for k,v in chains.items()}}}


def mutations():
    changes={}
    for mut in KEY:
        for d in (0,1,2):
            if mut in changes:
                break
            for s in SHIFTS:
                if mut in changes:
                    break
                src=emit(d,s)
                rows,anchors,os=oracle(d,s)
                for lab in ('baseline','seed',*range(d)):
                    x=run_one(d,s,lab,src,rows,anchors,os,mut)
                    if x['difference'] is not None:
                        capture=run_one(d,s,lab,src,rows,anchors,os,mut,True)
                        changes[mut]={'d':d,'s':s,'edit':lab,
                                      'detail':x['difference'],
                                      'trace':capture.get('trace')}
                        break
        if mut not in changes:
            raise AssertionError('Undetected mutant '+mut)
    return changes


def main():
    parser=argparse.ArgumentParser()
    g=parser.add_mutually_exclusive_group(required=True)
    g.add_argument('--write',type=Path)
    g.add_argument('--verify',type=Path)
    args=parser.parse_args()
    data={'schema':'loom-resume-desk/1','pin':PIN,
          'limits':{'labels':LABEL_CAP,'nodes_per_input':NODE_CAP,
                    'transitions_per_input_per_model':STEP_CAP},
          'depths':DEPTHS,'shifts':SHIFTS,'census':census(),'mutations':mutations()}
    encoded=(json.dumps(data,sort_keys=True,indent=2,ensure_ascii=True)+'\n').encode('ascii')
    if args.verify:
        assert args.verify.read_bytes()==encoded,'Result mismatch'
    else:
        args.write.write_bytes(encoded)
    print('PASS',data['census']['count'],'labels,',
          data['census']['by_outcome'],'maxima',data['census']['maxima'],
          'and',len(data['mutations']),'detected mutations')
    for k,x in data['mutations'].items():
        print('mutant',k,x['d'],x['s'],x['edit'],stable(x['detail']))


if __name__=='__main__':
    try:
        main()
    except Cap as e:
        raise SystemExit(f'CAPPED: {e}')
