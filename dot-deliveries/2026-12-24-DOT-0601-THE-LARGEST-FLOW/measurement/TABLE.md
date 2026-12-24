# Actual comparison, R2 admitted source only
All completed entries result; paid W/C; wall seconds excluding slot wait; record bytes. Previous R1 exit2 admission ledger separate. Incomplete prefixes not answers.
|family/size|n,m|direct per-place sum|one edge walk + immutable tuple updates|update/direct W|
|--|--|--|--|--:|
|control/sample|4,5|1; 13,279/845; 0.294s; 8,603,918 B|1; 9,785/713; 0.240s; 7,570,076 B|0.737|
|control/cycle|4,6|1; 15,823/1,028; 0.336s; 10,079,321 B|1; 11,450/832; 0.283s; 8,657,582 B|0.724|
|control/parallel|3,3|1; 7,455/472; 0.170s; 4,870,170 B|1; 6,115/435; 0.142s; 4,396,657 B|0.820|
|control/empty|2,0|1; 1,744/116; 0.050s; 1,113,898 B|1; 1,824/128; 0.054s; 1,173,652 B|1.046|
|control/zero|3,2|1; 5,581/346; 0.127s; 3,685,274 B|1; 4,793/338; 0.116s; 3,487,953 B|0.859|
|control/cap|4,5|0; 2,669/188; 0.054s; 1,537,248 B|0; 2,669/188; 0.085s; 1,536,609 B|1.000|
|control/balance|4,5|0; 9,554/619; 0.187s; 6,170,145 B|0; 7,331/563; 0.198s; 6,055,561 B|0.767|
|control/wrong-cut|4,5|0; 13,496/863; 0.321s; 8,674,807 B|0; 10,002/731; 0.284s; 7,638,313 B|0.741|
|control/out-range|4,5|0; 2,556/180; 0.052s; 1,459,531 B|0; 2,556/180; 0.054s; 1,458,924 B|1.000|
|control/oversize|4,5|0; 554/40; 0.021s; 274,116 B|0; 554/40; 0.020s; 273,990 B|1.000|
|control/s=t|4,5|0; 301/23; 0.020s; 182,886 B|0; 301/23; 0.017s; 182,801 B|1.000|
|control/malformed|4,5|0; 2,473/175; 0.058s; 1,421,522 B|0; 2,473/175; 0.059s; 1,420,930 B|1.000|
|control/wrong-kind|None,5|option.0(⟨⟩); 125/10; 0.016s; 113,048 B|option.0(⟨⟩); 125/10; 0.017s; 112,993 B|1.000|
|chain/2|2,1|1; 3,152/200; 0.079s; 2,044,657 B|1; 3,055/212; 0.077s; 2,077,365 B|0.969|
|chain/4|4,3|1; 8,760/541; 0.288s; 5,794,552 B|1; 6,766/486; 0.208s; 5,210,288 B|0.772|
|chain/8|8,7|1; 29,498/1,820; 0.605s; 19,209,664 B|1; 17,103/1,302; 0.609s; 16,441,702 B|0.580|
|chain/16|16,15|1; 110,914/6,947; 2.197s; 69,910,245 B|1; 49,314/4,078; 1.967s; 68,822,002 B|0.445|
|chain/32|32,31|1; 447,950/28,226; 8.884s; 266,825,372 B|1; 163,913/14,542; 10.960s; 375,027,387 B|0.366|
|chain/48|48,47|INCOMPLETE stream-cap; 536873460 B|INCOMPLETE stream-cap; 536884863 B|—|
|chain/64|64,63|NOT RUN after cap|NOT RUN after cap|—|
|chain/96|96,95|NOT RUN after cap|NOT RUN after cap|—|
|chain/128|128,127|NOT RUN after cap|NOT RUN after cap|—|
|dense-match/1|4,3|1; 8,762/541; 0.203s; 5,808,622 B|1; 6,768/486; 0.184s; 5,221,190 B|0.772|
|dense-match/2|6,8|1; 26,414/1,656; 0.501s; 17,177,661 B|1; 16,443/1,228; 0.469s; 14,461,155 B|0.623|
|dense-match/3|8,15|1; 59,925/3,851; 1.235s; 38,216,001 B|1; 32,153/2,490; 0.902s; 31,917,455 B|0.537|
|dense-match/4|10,24|1; 116,818/7,588; 2.175s; 71,996,603 B|1; 55,782/4,427; 1.692s; 61,371,247 B|0.478|
|dense-match/5|12,35|1; 201,607/13,183; 3.537s; 121,456,929 B|1; 88,443/7,175; 3.036s; 107,412,512 B|0.439|
|dense-match/6|14,48|1; 320,901/21,213; 9.023s; 189,605,302 B|1; 131,664/10,898; 5.712s; 175,198,803 B|0.410|
|dense-match/7|16,63|1; 478,966/31,863; 8.490s; 279,469,385 B|1; 186,448/15,718; 7.537s; 270,583,043 B|0.389|
|dense-match/8|18,80|1; 684,743/46,181; 14.345s; 394,168,380 B|1; 255,567/21,843; 11.387s; 400,427,712 B|0.373|
|dense-match/12|26,168|INCOMPLETE stream-cap; 536872586 B|INCOMPLETE stream-cap; 536877165 B|—|
|dense-match/16|34,288|NOT RUN after cap|NOT RUN after cap|—|
|dense-match/24|50,624|NOT RUN after cap|NOT RUN after cap|—|
|prior-match/matching-sample1|6,7|1; 23,437/1,468; 0.610s; 15,410,543 B|1; 14,707/1,096; 0.547s; 12,878,002 B|0.628|
|prior-match/matching-sample2|8,10|1; 41,785/2,644; 1.019s; 26,783,976 B|1; 23,435/1,801; 0.768s; 22,459,412 B|0.561|

Completed valid-shape pairs within paper allowance: 40

## Same matching incidence graph, archived 0591 vs new flow conversion
|matching family|0591 matching W/C|flow direct W/C|flow update W/C|
|--|--|--|--|
|1|2,343/143|8,762/541|6,768/486|
|2|7,302/437|26,414/1,656|16,443/1,228|
|3|18,127/1,124|59,925/3,851|32,153/2,490|
|4|37,655/2,419|116,818/7,588|55,782/4,427|
|5|69,343/4,577|201,607/13,183|88,443/7,175|
|6|115,680/7,775|320,901/21,213|131,664/10,898|
|7|179,749/12,287|478,966/31,863|186,448/15,718|
|8|INCOMPLETE|684,743/46,181|255,567/21,843|
|12|NOT RUN|INCOMPLETE|INCOMPLETE|
|16|NOT RUN|NOT RUN|NOT RUN|
|24|NOT RUN|NOT RUN|NOT RUN|
|matching-sample1|6,042/359|23,437/1,468|14,707/1,096|
|matching-sample2|7,253/429|41,785/2,644|23,435/1,801|
