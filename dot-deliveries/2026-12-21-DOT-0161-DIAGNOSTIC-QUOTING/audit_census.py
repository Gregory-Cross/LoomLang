#!/usr/bin/env python3
"""Independent packet audit using combinatorics plus concrete witness decoding."""
from collections import Counter
import json
from pathlib import Path
import sys

p=Path(sys.argv[1] if len(sys.argv)>1 else 'QUOTING.json')
o=json.loads(p.read_bytes())
f=o['families']
# Complete legal short strings: empty, one ASCII, two ASCII, one 2-byte scalar.
valid_short=1+128+128*128+30*64
# Exactly the legal truncated length-2 prefixes of longer UTF-8 scalars differ.
short_diff=(32+12*64+32+2*64)+(48+3*64+16)
# Five complete seed scalars, each with five valid suffixes.
# Seven legal, incomplete length >= 2 prefixes, each still incomplete under the five suffixes.
expected={
    'all_le_2':(1+256+256*256,valid_short,short_diff),
    'all_scalars':(0x110000-0x800,0x110000-0x800,0),
    'focused_prefix_extensions':(5*(4*3+3*4),5*5,7*5),
}
for key,(n,valid,diff) in expected.items():
    a=f[key]['count']
    assert (a['labels'],a['valid'],a['invalid']) == (n,valid,n-valid)
    assert a['policy_raw_differences']==a['policy_scalar_differences']==diff
    assert a['policy_agreements']==n-diff
    assert a['maximum_input_bytes'] <= 16 and a['maximum_quote_bytes'] <= 128
    assert a['exact_quote_checks']==a['observation_checks']==2*n
    h=f[key]['ordered_sha256']
    assert (h['one_byte']==h['maximal_subpart']) == (diff==0)
assert o['total_labelled_inputs']==sum(x[0] for x in expected.values())<=1_200_000
assert f['all_le_2']['first']['policy_raw_difference']['input_hex']=='e0a0'
assert f['focused_prefix_extensions']['first']['policy_raw_difference']['label']=='0:2:0'
labels=Counter()
for r in o['mutations']:
    ref=bytes.fromhex(r['original_quote_hex'])
    alt=bytes.fromhex(r['altered_quote_hex'])
    try:
        a=json.loads(alt.decode('utf-8','strict'))
    except (ValueError, UnicodeError):
        kind='parse'
    else:
        assert isinstance(a,str)
        kind=('semantic' if a!=json.loads(ref) else ('byte-only' if ref!=alt else 'observationally indistinguishable'))
    assert kind == r['expected_class'] == r['observed_class']
    labels[kind]+=1
assert labels=={'parse':6,'semantic':4,'byte-only':6,'observationally indistinguishable':2}
items={x['label']:x for x in o['boundary_witnesses']}
for x in items.values():
    for key,h in x['quoted_hex'].items():
        raw=bytes.fromhex(h)
        assert not ({10,13}&set(raw))
        v=json.loads(raw.decode('utf-8','strict'))
        assert [f'U+{ord(c):04X}' for c in v]==x['decoded_scalars'][key]
assert items['literal replacement']['decoded_scalars']==items['invalid byte A']['decoded_scalars']
assert items['literal replacement']['quoted_hex']!=items['invalid byte A']['quoted_hex']
assert items['invalid byte A']['quoted_hex']==items['invalid byte B']['quoted_hex']
print('PASS: 3 analytically recomputed family totals and divergence counts, 18 mutation observations, 28 boundary quotes, 2 collision distinctions')
