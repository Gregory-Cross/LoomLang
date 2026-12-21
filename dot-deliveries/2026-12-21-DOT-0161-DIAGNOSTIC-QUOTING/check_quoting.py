#!/usr/bin/env python3
"""Standalone byte-string formatter census. No repository code is run."""
from __future__ import annotations

import argparse
import codecs
from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
import sys

PIN = '554bea9417426cbcedfb2d0117e2b274058d5a66'
CASE_CAP, INPUT_CAP, QUOTE_CAP = 1_200_000, 16, 128
ASCII_QUOTE = b'"'
ESCAPE = bytes([0x5c])
HEX_REPLACEMENT = b'\\ufffd'
SENTINEL = chr(0xdcff)  # No strict UTF-8 scalar can equal this surrogate.
REPLACEMENT = chr(0xfffd)
SHORT = {8: b'b', 12: b'f', 10: b'n', 13: b'r', 9: b't'}
SEEDS = tuple(map(bytes.fromhex, (
    'E0 A0 80', 'ED 9F BF', 'ED A0 80', 'EF BF BD',
    'F0 90 80 80', 'F4 8F BF BF', 'F4 90 80 80',
)))
SUFFIXES = (b'', b'"', ESCAPE, bytes([10]), bytes.fromhex('C2 A2'))
POLICIES = ('one_byte', 'maximal_subpart')


def branch_decode(data: bytes, i: int) -> tuple[bool, int]:
    """Decode only width/validity for the non-ASCII branch, by legal prefixes."""
    first = data[i]
    assert first >= 128
    if 0xc2 <= first <= 0xdf:
        width, low, high = 2, 0x80, 0xbf
    elif 0xe0 <= first <= 0xef:
        width = 3
        low = 0xa0 if first == 0xe0 else 0x80
        high = 0x9f if first == 0xed else 0xbf
    elif 0xf0 <= first <= 0xf4:
        width = 4
        low = 0x90 if first == 0xf0 else 0x80
        high = 0x8f if first == 0xf4 else 0xbf
    else:
        return False, 1
    for j in range(1, width):
        if i + j == len(data) or not low <= data[i+j] <= high:
            return False, j  # longest legal (incomplete) prefix, at least 1
        low, high = 0x80, 0xbf
    return True, width


def branch_quote(data: bytes, policy: str, mutation: str = ''):
    """Run the source-style byte dispatch under one explicit invalid policy."""
    answer = bytearray(ASCII_QUOTE)
    events = []
    i = 0
    while i < len(data):
        first = data[i]
        j = i+1
        if first == 0x22:
            out = (b'' if mutation == 'bare_quote' else ESCAPE) + ASCII_QUOTE
            tag = 'quote'
        elif first == 0x5c:
            out = (b'' if mutation == 'bare_backslash' else ESCAPE) + ESCAPE
            tag = 'backslash'
        elif first in SHORT:
            if mutation == 'bare_lf' and first == 10:
                out = bytes([10])
            elif mutation == 'double_escape' and first == 10:
                out = ESCAPE * 2 + SHORT[first]
            else:
                out = ESCAPE + SHORT[first]
            tag = 'short_control'
        elif first < 0x20:
            digits = (f'{first:04X}' if mutation == 'uppercase_hex'
                      else f'{first:04x}').encode('ascii')
            out, tag = ESCAPE+b'u'+digits, 'hex_control'
        elif first < 0x80:
            out, tag = bytes([first]), 'ascii_copy'
            if first == 0x2f and mutation == 'solidus_escape':
                out = ESCAPE + out
        else:
            valid, width = branch_decode(data, i)
            if valid:
                j = i + width
                out, tag = data[i:j], 'valid_multibyte'
                if out == bytes.fromhex('ef bf bd'):
                    tag = 'literal_replacement'
                    if mutation == 'literal_as_escape':
                        out, tag = HEX_REPLACEMENT, 'replacement'
                    elif mutation == 'origin_only':
                        tag = 'replacement'
            else:
                j = i + (1 if policy == 'one_byte' else width)
                if mutation == 'swallow_ascii' and j < len(data) and data[j] < 0x80:
                    j += 1
                out, tag = HEX_REPLACEMENT, 'replacement'
        answer.extend(out)
        events.append((i, j, tag))
        i = j
    answer.extend(ASCII_QUOTE)
    return bytes(answer), events


def one_error(error):
    return SENTINEL, error.start + 1


def maximal_error(error):
    return SENTINEL, error.end


codecs.register_error('loom_quote_single_byte', one_error)
codecs.register_error('loom_quote_python_error_end', maximal_error)
ERRORS = dict(zip(POLICIES, ('loom_quote_single_byte', 'loom_quote_python_error_end')))
PARSER = json.JSONDecoder()


def independent(data, policy, valid):
    # Python's decoder, not branch_decode, identifies valid scalars and
    # errors. For 'maximal_subpart' the independent side uses the .end bound
    # as observed on this interpreter, not a claim about the OCaml library.
    value = data.decode('utf-8', 'strict' if valid else ERRORS[policy])
    # Keep error-origin and literal U+FFFD distinct in the raw-byte oracle.
    payload = HEX_REPLACEMENT.join(
        json.dumps(part, ensure_ascii=False).encode('utf-8')[1:-1]
        for part in value.split(SENTINEL)
    )
    return ASCII_QUOTE + payload + ASCII_QUOTE, value.replace(SENTINEL, REPLACEMENT)


def observation(quoted):
    body = quoted.decode('utf-8', 'strict')
    if '\r' in body or '\n' in body:
        raise ValueError('raw CR/LF')
    value, end = PARSER.raw_decode(body)
    if end != len(body) or not isinstance(value, str):
        raise ValueError('not exactly one JSON string')
    return value


def short_cases():
    for length in range(3):
        for digits in itertools.product(range(256), repeat=length):
            data = bytes(digits)
            yield f'{length}:{data.hex()}', data


def scalar_cases():
    for n in range(0x110000):
        if not 0xd800 <= n <= 0xdfff:
            yield f'U+{n:06X}', chr(n).encode('utf-8')


def focused_cases():
    for si, seed in enumerate(SEEDS):
        for pre in range(1, len(seed)+1):
            for xi, append in enumerate(SUFFIXES):
                yield f'{si}:{pre}:{xi}', seed[:pre]+append


def frame_update(digest, *fields):
    for f in fields:
        digest.update(len(f).to_bytes(4, 'big'))
        digest.update(f)


def basic_witness(label, data, quotes, values, events):
    return dict(
        label=label, input_hex=data.hex(), quoted_hex={p: quotes[p].hex() for p in POLICIES},
        quoted_text={p: quotes[p].decode('utf-8') for p in POLICIES},
        decoded_scalars={p: [f'U+{ord(c):04X}' for c in values[p]] for p in POLICIES},
        branch_events={p: events[p] for p in POLICIES},
    )


def witness(label, data):
    quotes, values, events = {}, {}, {}
    for p in POLICIES:
        quotes[p], events[p] = branch_quote(data, p)
        values[p] = observation(quotes[p])
    return basic_witness(label, data, quotes, values, events)


MUTANTS = (
    ('bare_lf', '0a', 'parse'), ('bare_quote', '22', 'parse'),
    ('bare_backslash', '5c', 'parse'), ('uppercase_hex', '0b', 'byte-only'),
    ('solidus_escape', '2f', 'byte-only'), ('double_escape', '0a', 'semantic'),
    ('swallow_ascii', 'c241', 'semantic'), ('literal_as_escape', 'efbfbd', 'byte-only'),
    ('origin_only', 'efbfbd', 'observationally indistinguishable'),
)


def mutations():
    records = []
    for mutation, bytes_in, expected_class in MUTANTS:
        for p in POLICIES:
            ba = bytes.fromhex(bytes_in)
            ref, refevents = branch_quote(ba, p)
            altered, events = branch_quote(ba, p, mutation)
            value = observation(ref)
            try:
                v2 = observation(altered)
            except (ValueError, UnicodeError) as e:
                changed_class, other = 'parse', type(e).__name__
            else:
                other = [f'U+{ord(x):04X}' for x in v2]
                changed_class = ('semantic' if value != v2 else
                                 'byte-only' if ref != altered else 'observationally indistinguishable')
            assert changed_class == expected_class and refevents != events or (
                changed_class == expected_class and ref != altered
            ), (mutation, p, changed_class)
            if changed_class == 'observationally indistinguishable':
                assert ref == altered and refevents != events
            records.append(dict(
                mutation=mutation, policy=p, expected_class=expected_class,
                observed_class=changed_class, input_hex=bytes_in,
                original_quote_hex=ref.hex(), altered_quote_hex=altered.hex(),
                original_scalars=[f'U+{ord(x):04X}' for x in value], altered_result=other,
                original_branch_events=refevents, altered_branch_events=events,
            ))
    return records


def census():
    families = {}
    total = Counter()
    for name, gen in (('all_le_2', short_cases), ('all_scalars', scalar_cases),
                      ('focused_prefix_extensions', focused_cases)):
        count = Counter()
        orders = {k: hashlib.sha256() for k in ('input', *POLICIES)}
        first = {}
        for label, data in gen():
            total['labels'] += 1
            assert total['labels'] <= CASE_CAP and len(data) <= INPUT_CAP
            try:
                strict_value = data.decode('utf-8')
            except UnicodeDecodeError:
                valid, strict_value = False, None
            else:
                valid = True
            count['labels'] += 1
            count['valid' if valid else 'invalid'] += 1
            count['maximum_input_bytes'] = max(count['maximum_input_bytes'], len(data))
            quotes, values, events = {}, {}, {}
            for p in POLICIES:
                quotes[p], events[p] = branch_quote(data, p)
                oracle_quote, expected_scalars = independent(data, p, valid)
                assert len(quotes[p]) <= QUOTE_CAP and quotes[p] == oracle_quote, (name, label, p, data.hex())
                values[p] = observation(quotes[p])
                assert values[p] == expected_scalars, (name, label, p)
                if valid:
                    assert values[p] == strict_value
                count['exact_quote_checks'] += 1
                count['observation_checks'] += 1
                count[f'{p}_injected_replacements'] += sum(ev[2] == 'replacement' for ev in events[p])
                count['maximum_quote_bytes'] = max(count['maximum_quote_bytes'], len(quotes[p]))
            qdiff = quotes[POLICIES[0]] != quotes[POLICIES[1]]
            sdiff = values[POLICIES[0]] != values[POLICIES[1]]
            assert not (valid and qdiff)
            count['policy_raw_differences'] += int(qdiff)
            count['policy_scalar_differences'] += int(sdiff)
            count['policy_agreements'] += int(not qdiff)
            for k, needed in (('invalid', not valid), ('invalid_policy_agreement', not valid and not qdiff),
                              ('policy_raw_difference', qdiff), ('policy_scalar_difference', sdiff)):
                if needed and k not in first:
                    first[k] = basic_witness(label, data, quotes, values, events)
            lb = label.encode('ascii')
            n = name.encode('ascii')
            frame_update(orders['input'], n, lb, data)
            for p in POLICIES:
                frame_update(orders[p], n, lb, data, quotes[p])
        for k in ('valid', 'invalid', 'policy_raw_differences', 'policy_scalar_differences'):
            count.setdefault(k, 0)
        families[name] = {'count': dict(count), 'first': first,
                          'ordered_sha256': {k: h.hexdigest() for k, h in orders.items()}}
    assert families['all_le_2']['count']['labels'] == 65793
    assert families['all_scalars']['count']['labels'] == 1112064
    assert families['focused_prefix_extensions']['count']['labels'] == 120
    assert total['labels'] == 1_177_977
    witnesses = [witness(label, bytes.fromhex(hexes)) for label, hexes in (
        ('empty', ''), ('five short escapes', '080c0a0d09'), ('other controls', '00010b1f'),
        ('quote backslash solidus DEL', '225c2f7f'), ('UTF-8 line-like codepoints', 'c285e280a8e280a9'),
        ('literal replacement', 'efbfbd'), ('invalid byte A', '80'), ('invalid byte B', '81'),
        ('truncated restricted lead', 'e0a0'), ('illegal surrogate prefix', 'eda080'),
        ('valid scalar after two-byte invalid prefix', 'e0a0c2a2'),
        ('quote byte after two-byte invalid prefix', 'e0a022'),
        ('largest scalar', 'f48fbfbf'), ('past largest scalar', 'f4908080'),
    )]
    assert witnesses[5]['quoted_hex'] != witnesses[6]['quoted_hex']
    assert witnesses[5]['decoded_scalars'] == witnesses[6]['decoded_scalars']
    assert witnesses[6]['quoted_hex'] == witnesses[7]['quoted_hex']
    return {
        'schema': 'loom-quote-desk/1', 'pin': PIN, 'total_labelled_inputs': total['labels'],
        'limits': dict(labels=CASE_CAP, input_bytes=INPUT_CAP, quote_bytes=QUOTE_CAP),
        'decoder_models': {
            'one_byte': 'Advance one byte when non-ASCII decoding fails.',
            'maximal_subpart': 'On failure advance the longest incomplete prefix of a legal UTF-8 scalar, or one for an illegal lead.',
            'oracle': 'Python UTF-8 decoder (error.start+1 or error.end), independent JSON serializer/parser.',
        },
        'order_description': {
            'all_le_2': 'Length, then ascending byte lexicographic; label length:lower-case-hex.',
            'all_scalars': 'Ascending scalar value, surrogates omitted; label U+ and 6 upper-case hexadecimal digits.',
            'focused_prefix_extensions': 'Zero-based seed index, 1-based prefix length, zero-based suffix index; label seed:prefix:suffix.',
            'seeds_hex': [s.hex() for s in SEEDS], 'suffixes_hex': [s.hex() for s in SUFFIXES],
        },
        'digest_description': 'Per row, 4-byte big-endian length then bytes of each field: family ASCII, label ASCII, input bytes, and (output digests only) quote bytes. SHA-256 of concatenated records, ordered as above.',
        'families': families, 'mutations': mutations(), 'boundary_witnesses': witnesses,
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    group = ap.add_mutually_exclusive_group(required=True)
    group.add_argument('--write', type=Path)
    group.add_argument('--verify', type=Path)
    opt = ap.parse_args()
    data = census()
    b = (json.dumps(data, ensure_ascii=True, sort_keys=True, indent=2) + '\n').encode('utf-8')
    if opt.write is not None:
        opt.write.write_bytes(b)
    else:
        assert opt.verify.read_bytes() == b, 'packet differs from regenerated bytes'
    print(f'Python {sys.version.split()[0]}: {data["total_labelled_inputs"]:,} labelled inputs; no cap')
    for name,fam in data['families'].items():
        print(name, json.dumps(fam['count'], sort_keys=True))
        print('ordered SHA-256', json.dumps(fam['ordered_sha256'], sort_keys=True))
    print(f'{len(data["mutations"])} labelled mutation-policy probes; byte/scalar/parse classes agree')
    print('QUOTING.json', hashlib.sha256(b).hexdigest(), len(b), 'bytes')


if __name__ == '__main__':
    main()
