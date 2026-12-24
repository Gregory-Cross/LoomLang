Separate benign counted-input boundary, not resource exhaustion. Minimal
valid E4 unary local document, pad with spaces to exact byte length
7,999,999 and 8,000,000 (no required final LF). Both should return exact
same logical record as short start; 8,000,001 should be refused (raw
document or counted transport boundary). Only recognized prefix comparison
where a refusal, not exact byte location at external transport. Both
observers. Keep raw bytes in bounded memory/temp input and delete it,
no raw captures published. 8MB no other allocations engineered to fail.
