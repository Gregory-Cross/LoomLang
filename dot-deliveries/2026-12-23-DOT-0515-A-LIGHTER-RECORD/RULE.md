PROPOSED transport for a later edition, not a change to E3.
A light stream starts with empty preceding-row context.
Each canonical full JSON object plus LF becomes [mask,object] plus LF, compact UTF-8, sorted keys.
Bits 0,1,2,3 mean batch,start,observer,start_context respectively.
An existing member may be omitted only when it is in the preceding full row and its canonical JSON bytes match.
Set its bit, remove that member from object; unset bits mean retain what was present, including null.
Restore omitted members from preceding full row and then use this restored row for the next context.
Mask must be an integer 0 through 15; no omitted field may also be present. Initially all bits are zero.
A noncanonical or unparsed full line becomes [null,base64-of-exact-bytes] plus LF and resets context.
Reconstruct exact original bytes including LF; refuse noncanonical light syntax, invalid masks, or a set bit with unavailable source.
No semantic claim follows from this transport equality.
