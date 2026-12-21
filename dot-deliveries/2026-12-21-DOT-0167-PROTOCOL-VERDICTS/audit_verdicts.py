#!/usr/bin/env python3
"""Independent packet-only checks for 0167. Stdlib, no imports of either model."""
import collections
import hashlib
import json
from pathlib import Path
import sys


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def j(x, ascii=False):
    return json.dumps(x, ensure_ascii=ascii, separators=(",", ":"), allow_nan=False)


def encode_path(p):
    return ''.join('/' + str(k).replace('~','~0').replace('/','~1') for k in p)


def signature(value):
    """Flatten a JSON value into a path-index of exact per-node labels."""
    records = {}
    pending = [((), value)]
    while pending:
        path, val = pending.pop()
        if type(val) is dict:
            records[path] = ('object', tuple(sorted(val)))
            pending.extend((path + (key,), v) for key, v in val.items())
        elif type(val) is list:
            records[path] = ('array', len(val))
            pending.extend((path + (i,), v) for i, v in enumerate(val))
        else:
            records[path] = ('base', j(val))
    return records


def changed_tree(x, path, direction, row):
    if path:
        first, *rest = path
        if type(x) is list:
            return [changed_tree(y, rest, direction, row) if i == first else y
                    for i, y in enumerate(x)]
        if direction == 'delete_member' and not rest:
            return {k: v for k, v in x.items() if k != first}
        return {k: changed_tree(v, rest, direction, row) if k == first else v for k, v in x.items()}
    if direction in ('scalar_substitution', 'supplied_wrong_type'):
        return row["replacement"]
    if direction == 'swap_adjacent':
        i = row["left_index"]
        return x[:i] + [x[i+1], x[i]] + x[i+2:]
    if direction == 'reverse_object_keys':
        return {k: x[k] for k in reversed(x)}
    raise AssertionError(direction)


def rendered_bytes(expected, row):
    mode = row['kind']
    obj = expected
    if mode in ('scalar_substitution','supplied_wrong_type','delete_member','swap_adjacent','reverse_object_keys'):
        obj = changed_tree(expected, row['path'], mode, row)
    if mode == 'supplied_wrong_type':
        return json.dumps(obj).encode('utf-8') + bytes([10])
    line = j(obj).encode('utf-8')
    if (expected['case'] == 'at3-quote' and mode != 'alternate_quote_spelling'
            and obj.get('rendered') == expected['rendered']):
        token = j('rendered').encode('utf-8') + b':'
        old = token + j(expected['rendered']).encode('utf-8')
        assert line.count(old) == 1
        line = line.replace(old, token + bytes.fromhex(expected['quoted_hex']))
    new = bytes([10])
    if mode == 'internal_space':
        return b'{ ' + line[1:] + new
    if mode in ('format_lf', 'move_lf_inside'):
        return b'{' + new + line[1:] + (new if mode == 'format_lf' else b'')
    if mode == 'omit_lf':
        return line
    return line + new * (2 if mode == 'double_lf' else 1)


def family_counts(o):
    n = collections.Counter()
    assert set(o["inventory"]) == set(o["baselines"]) == set(o["scalar_census"])
    assert sum(len(item["protocol_cases"]) for item in o["rows"]) == 10
    assert len({name for item in o["rows"] for name in item["protocol_cases"]}) == 10
    assert len(o["rows"]) == 12
    for name, cell in o["inventory"].items():
        assert [r['row'] for r in o['rows'] if name in r['protocol_cases']] == [cell['row']]
        shape = signature(cell['expected'])
        leaves = {encode_path(p): (p, label) for p, (kind, label) in shape.items() if kind == 'base'}
        assert len(leaves) == cell['scalar_count']
        all_leaves = o["scalar_census"][name]
        assert leaves.keys() == all_leaves.keys()
        for p, (raw_path, label) in leaves.items():
            assert all_leaves[p]['path'] == list(raw_path) and j(all_leaves[p]['value']) == label
        n["baseline"] += 1
        n["scalar_substitution"] += 7 * len(leaves)
        n["delete_member"] += sum(len(keys) for kind, keys in shape.values() if kind == 'object')
        n["swap_adjacent"] += sum(max(0, size-1) for kind, size in shape.values() if kind == 'array')
        n["reverse_object_keys"] += sum(len(keys) >= 2 for kind, keys in shape.values() if kind == 'object')
        n.update(dict.fromkeys(['internal_space','omit_lf','double_lf','format_lf','exit_nonzero','stderr_nonempty'],1))
    n.update({'move_lf_inside':1, 'alternate_quote_spelling':1, 'supplied_wrong_type':2})
    return n


def main(o):
    label_set, accepted, equals, max_size = set(), [], 0, 0
    mutations, first, by_kind = collections.Counter(), {}, collections.Counter()
    for r in o["records"]:
        name, op = r["case"], r["kind"]
        cell = o["inventory"][name]
        expected = cell['expected']
        label = (name, op, tuple(r['path']), r.get('left_index'), j(r.get('replacement')))
        assert label not in label_set
        label_set.add(label)
        assert r['pointer'] == encode_path(r['path'])
        raw = rendered_bytes(expected, r)
        assert len(raw) == r['stdout_bytes'] and sha(raw) == r['stdout_sha256']
        assert r['exit'] == (2 if op == 'exit_nonzero' else 0)
        assert r['stderr'] == ('synthetic stderr\n' if op == 'stderr_nonempty' else '')
        max_size = max(max_size, len(raw))
        actual = json.loads(raw.decode('utf-8'))
        eq = signature(expected) == signature(actual)
        quote = name != 'at3-quote' or bytes.fromhex(expected['quoted_hex']) in raw
        end, one = raw[-1] == 10, list(raw).count(10) == 1
        clean = (r['exit'] == 0) and (r['stderr'] == '')
        ok = eq and end and one and quote and clean
        assert r['parsed'] and r['decoded_equal'] == eq and r['quote_gate'] == quote
        assert r['trailing_lf'] == end and r['exactly_one_lf'] == one
        assert r['process_gate'] == clean and r['raw_gate'] == (end and one and quote)
        assert r['accepted'] == ok
        if op == 'baseline':
            assert ok and o['baselines'][name]['stdout'].encode() == raw
        elif ok:
            accepted.append(r['id'])
        by_kind[op] += 1
        equals += eq
        # Independently derive differences here for a *single* planted change in
        # the tested families, not as definitions on other arbitrary messages.
        candidates = []
        if not ok:
            if clean and quote and end and one:
                if expected == actual:
                    candidates.append('python_scalar_equality')
                if op == 'delete_member':
                    candidates.append('ignore_object_membership')
                if op == 'swap_adjacent':
                    candidates.append('ignore_array_order')
            if eq and clean and quote and one and not end:
                candidates.append('ignore_trailing_lf')
            if eq and clean and quote and end and not one:
                candidates.append('ignore_exactly_one_lf')
            if eq and clean and end and one and not quote:
                candidates.append('ignore_exact_quote')
            if eq and quote and end and one and not r['stderr'] and r['exit']:
                candidates.append('ignore_exit')
            if eq and quote and end and one and r['exit'] == 0 and r['stderr']:
                candidates.append('ignore_stderr')
        for candidate in candidates:
            mutations[candidate] += 1
            first.setdefault(candidate, (r['id'],raw.decode()))
    assert by_kind == family_counts(o)
    assert equals == o["counts"]["decoded_equal"] and max_size == o["observed_max_stdout_bytes"]
    assert o["counts"]["accepted"] == len(accepted) + 10
    assert accepted == o["equality_acceptance_labels_excluding_baseline"]
    assert list(mutations) and set(mutations) == o['mutants'].keys()
    for m, count in mutations.items():
        wl = o['mutants'][m]['first_witness']
        assert o['mutants'][m]['differing_labels'] == count
        assert (wl['id'],wl['stdout']) == first[m]
    assert len(o['source_negative_controls']) == 2
    for c in o['source_negative_controls']:
        actual = json.loads(c['actual_stdout'])
        case = actual['case']
        exp = o['inventory'][case]['expected']
        assert actual == exp and signature(actual) != signature(exp)
    print(f"Independent export audit PASS: {len(label_set)} raw digests and observations, "
          f"{len(accepted)} equivalent labels, {len(mutations)} weakened checks and two source negatives.")


if __name__ == '__main__':
    main(json.loads(Path(sys.argv[1]).read_bytes()))
