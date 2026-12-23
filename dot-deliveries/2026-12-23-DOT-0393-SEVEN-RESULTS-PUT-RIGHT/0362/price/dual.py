"""Optional fail-closed second-reader preflight, still only conditional.
A full normalized projection match is not full raw E3 admission."""
import reader_bridge,checker_a,checker_b
def verify(raw,certificate,arm='A'):
    evidence=reader_bridge.check(raw)
    if evidence['status']!='ADMITTED-SUBSET' or evidence['projection_equal'] is not True:
        return 'UNKNOWN','independent normalized boundary unavailable or mismatched',evidence
    status,reason=(checker_a if arm=='A' else checker_b).verify(raw,certificate)
    return status,reason,evidence
