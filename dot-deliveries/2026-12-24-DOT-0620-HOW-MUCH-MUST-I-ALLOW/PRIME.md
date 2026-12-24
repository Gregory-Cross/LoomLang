# Before running the prime certificate checker (08, edition 4)

This allowance pays for checking a certificate, not for finding one. It is enough for logical paid events on finite admitted contents, including certificates rejected by this checker. It does not guarantee admission of malformed document bytes, physical machine resources, delivery of its record, or that a result means prime rather than a rejected certificate. External interruptions can stop earlier.

1. Count the greatest binary width of every natural in your input, and of every tuple's number of fields. A zero or one is one binary digit. A case carries one payload: count inside the payload, not its tag. Call the maximum of these widths and 3 D. For ordinary shelf prime input, include n, each g, q, k, t, and every list length (including each factor list, each four-field row and each two-field pair). Count repeated occurrences separately.
2. If the input is not a two-field tuple, use check2 with L=I=R=0. Otherwise the two fields are n and claim. For claim.0 (prime), count its certificate: L leaf or non-internal certificate values (count each malformed non-pcert.1 value once as a leaf), I internal pcert.1 nodes, R factor rows. An internal certificate has two payload fields g and factor-list; if this shape is wrong, count just one internal. If the factor-list is a tuple, count every row, even malformed rows. Descend into the fourth field of every four-field row, even if incorrect; other rows add no child. For a well-formed certificate this just counts every leaf, internal tree node, and factor row. Other claims use L=I=R=0; claim.1 composite uses check1 regardless of the payload shape, and anything else check2. A two-field pair with claim.0 uses check0 even if its n or certificate is wrong. The tag name and declared number of alternatives must match: claim has 3, pcert has 2. Otherwise treat the value as the other-shape category (a malformed certificate child is one leaf).
3. Find D in this table (pairs are work/construction), multiply each column leaf, internal, row by L,I,R and add the base check column. Use both totals as the grant. The price does not depend on which tree values are interned/shared.

|D|check0|check1|check2|leaf|internal|row|
|--:|--:|--:|--:|--:|--:|--:|
|3|102/7|551/34|142/12|161/11|2272/161|3111/209|
|4|113/8|618/38|158/14|178/12|3271/242|4466/316|
|5|124/9|687/42|174/16|195/13|4598/341|6221/447|
|6|135/10|758/46|190/18|212/14|6121/458|8250/602|
|7|154/11|883/50|218/20|245/15|8152/593|11031/781|
|8|165/12|958/54|234/22|262/16|10259/746|13838/984|
|9|176/13|1035/58|250/24|279/17|12690/917|17065/1211|
|10|187/14|1114/62|266/26|296/18|15629/1106|20902/1462|
|11|198/15|1195/66|282/28|313/19|18796/1313|25075/1737|
|12|209/16|1278/70|298/30|330/20|22359/1538|29758/2036|
|13|220/17|1363/74|314/32|347/21|26394/1781|35033/2359|
|14|231/18|1450/78|330/34|364/22|30881/2042|40886/2706|
|15|250/19|1591/82|358/36|397/23|36260/2321|48083/3077|
|16|261/20|1682/86|374/38|414/24|41683/2618|55162/3472|

Example: n=7, g=3 and rows (q,k,t)=(2,1,3),(3,1,2), with leaf for 2 and for 3 an internal g=2, row (2,1,1) to a leaf. D=3, L=2, I=2, R=3. Allowance=(102,7)+2(161,11)+2(2272,161)+3(3111,209)=(14301,978). It can pay less. Changing t to 2 in the first row does not change those counts or allowance.

For larger D the following arithmetic replaces the table; all the symbols are pairs unless specified. Addition and scaling are coordinatewise. Define p=bits(4D+4), q=bits(6D+4). Set r=(1,0), g=(D+2,0), l=(D+1,D), c=(4D+4+4p,2), e=(max(c.work,3D+4+4q)−c.work,0), s=(5D+2+4p,D), a=(5D+3+4p,D), m=(D²+10D+8p,2D), v=(D²+14D+13+8q,2D+4), h=(3D+2+4bits(2D+4),D), b=(D+4+4bits(2D+6),1). The base and repeated portions are:
- M=2r+m, H=4r+m+v+g, P=5r+D(20r+3c+b+h+2H)+3r+c.
- T=D(15r+2c+e+s+M)+4r+c.
- check0=16r+l+2g+2c; check1=46r+2l+11c+e+4g+M; check2=16r+2l+3c+2g.
- leaf=13r+4c+l; internal=50r+10c+2g+s+2l+5r+2c+P; row=74r+14c+e+5g+a+l+M+P+T.

This is deliberately conservative. It bounds every visited branch separately and uses the greatest possible operand widths for expensive operations. A wrong certificate often rejects early, so its required allowance may be far less. A logical allowance is not an estimate of seconds or memory.

## Joined E4 adjustment
The exact bound in the joined e4/05 patch adds one work to bound0. Add 1W to the final total in this earlier page when using the exact joined graph. The example n=7 grant becomes 14302/978. Never apply this calculator to arbitrary program bytes.
