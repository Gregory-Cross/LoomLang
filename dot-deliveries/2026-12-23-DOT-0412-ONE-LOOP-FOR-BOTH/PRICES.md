# Quote data and payment lineage (PROPOSED)
| Event | Quote W/C | Read used to quote | Event that paid for obtaining/recording it |
|---|---|---|---|
| count operand expression | existing row | ordinary operands | ordinary E3 prior events |
| seed operand (if present) | existing row | ordinary operands | ordinary E3 prior events |
| count-kind branch | structural | validated kind only | admission or paid formation header; operand read paid |
| count.read U | bits(n)+1/0 | validated width only; Stage reads all digits | header from admission or paid construction; this event pays digits and records n at Commit |
| reserve U | n+1/n+1 | recorded exact n | count.read Commit, not a free payload read |
| header I | 1/1 | no value | fixed row |
| turn either | 1+bits(i)/bits(i) | private counter width; Stage constructs i digits | fixed initial 0 or previous paid turn's bounded increment; current event pays copying index |
| body | ordinary rows | operands | ordinary prior events |
| append I | 1+h(v)/1 | validated contribution h(v), fixed one slot | obtained body value's formation/admission supplied metadata; append pays one retained-reference read and slot, no scan of digits |
| fill U | h(v)/0 | validated contribution only | as append; slot paid at reserve |
| structural advance/final | 0/0 | previously paid index/row count/refs | no quote; bounded bookkeeping in turn/append/initial header and last update |
Work before allocation, work and construction atomic. A paid reserve can be huge; quote calculation must use exact/capped arithmetic, not allocate first. Incremental never quotes from n; it still tests loop bound as structural control, repeated test and private counter's metadata update need an explicit C1 bound in a real implementation. We assume an admitted bound header, retained natural, O(bits(i)+1) comparison using width first; if equal widths compare at most bits(i) digits. Final false test likewise bounded by last turn or fixed zero-width metadata. Avoid scanning entire n when widths differ; no quote is derived from an unpaid digit scan. This is a logical tariff proposal, no proof of physical memory/backing or exact native time. X = sum body prices; total paid excluding count/seed expression and top entry: last = sum turn+X; I row = 1/1 + sum(turn+body+(1+h(v),1)); U row = (bits(n)+1,0)+(n+1,n+1)+sum(turn+body+(h(v),0)). Funded U exceeds I by bits(n)+1 work, same C; distinct first unpaid events. Row-only value equal to dynamic tuple, but E3 cannot construct arbitrary flat tuple from fixed arity nodes; compare decoded chains instead.
