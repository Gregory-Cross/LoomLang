"""Finite abstract terminal/byte contract; not the repository's comparer."""
from itertools import product, permutations
from collections import Counter

# each side's data, EOF, normal exit; separate observation failures
EVENTS=('C_DATA','R_DATA','C_EOF','R_EOF','C_OK','R_OK','C_OTHER','R_OTHER','LIMIT','TOOL')
def classify(events, left=b'x\n', right=b'x\n'):
    seen=set(events)
    if 'LIMIT' in seen or 'TOOL' in seen:
        return 'UNKNOWN'
    if any(a in seen and b in seen for a,b in [('C_OK','C_OTHER'),('R_OK','R_OTHER')]):
        return 'UNKNOWN'
    ended=('C_EOF' in seen and 'R_EOF' in seen and
           bool({'C_OK','C_OTHER'}&seen) and bool({'R_OK','R_OTHER'}&seen))
    if not ended:
        return 'UNKNOWN'
    data_left=left if 'C_DATA' in seen else b''
    data_right=right if 'R_DATA' in seen else b''
    return 'EQUAL' if 'C_OK' in seen and 'R_OK' in seen and data_left==data_right else 'DIFFERENT'

def main():
    tally=Counter(); assignments=0
    # All lengths through 5, including duplicated observations: model treats identical evidence idempotently.
    for length in range(6):
        for events in product(EVENTS,repeat=length):
            a=classify(events)
            assert a==classify(tuple(reversed(events)))
            if a=='EQUAL':
                assert {'C_EOF','R_EOF','C_OK','R_OK'} <= set(events)
                assert 'LIMIT' not in events and 'TOOL' not in events
            tally[a]+=1;assignments+=1
    healthy=('C_DATA','R_DATA','C_EOF','R_EOF','C_OK','R_OK')
    cases=[('healthy',b'x\n',b'x\n','EQUAL'),('first',b'x\n',b'y\n','DIFFERENT'),('last',b'xy',b'xz','DIFFERENT'),('missing LF',b'x\n',b'x','DIFFERENT'),('empty',b'',b'','EQUAL')]
    total=0
    for label,a,b,want in cases:
        for events in permutations(healthy):
            assert classify(events,a,b)==want
            assert classify(events+('LIMIT',),a,b)=='UNKNOWN'
            assert classify(events+('TOOL',),a,b)=='UNKNOWN'
            total+=3
        print(label,720,'permutations + failure controls')
    print('sequence length 0..5',assignments,dict(tally))
    print('complete schedule cases and cap/tool controls',total)
    print('SOURCE execution: NOT RUN. EQUAL is the abstract byte/exit contract, not E2 stream grammar acceptance.')
if __name__=='__main__':
    main()
