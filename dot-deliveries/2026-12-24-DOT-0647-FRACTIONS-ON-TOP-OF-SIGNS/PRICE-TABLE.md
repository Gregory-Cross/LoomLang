# Observed best/worst prices by digit width
Whole unary-entry run incl caller. W and C extrema independently selected, finite samples only; may be different starts. 0/0 ratio not used. Binary and decimal panels distinct; prices are exact for each observation, not universal extrema.

## binary digits
|Digits|Operation|n|W min/max (case IDs)|C min/max (case IDs)|
|---|---|---:|---|---|
|1|fromTwo|5|40/374 (width-1-fromTwo-4, width-1-fromTwo-3)|2/37 (width-1-fromTwo-4, width-1-fromTwo-3)|
|1|fracAdd|5|523/655 (width-1-fracAdd-3, width-1-fracAdd-2)|44/54 (width-1-fracAdd-3, width-1-fracAdd-2)|
|1|fracSub|5|557/689 (width-1-fracSub-4, width-1-fracSub-2)|48/58 (width-1-fracSub-4, width-1-fracSub-2)|
|1|fracMul|5|398/476 (width-1-fracMul-0, width-1-fracMul-1)|31/37 (width-1-fracMul-0, width-1-fracMul-1)|
|1|fracDiv|3|434/494 (width-1-fracDiv-0, width-1-fracDiv-1)|37/43 (width-1-fracDiv-0, width-1-fracDiv-1)|
|1|fracCmp|5|177/178 (width-1-fracCmp-0, width-1-fracCmp-1)|12/12 (width-1-fracCmp-0, width-1-fracCmp-0)|
|1|wholeRest|3|387/439 (width-1-wholeRest-0, width-1-wholeRest-1)|42/46 (width-1-wholeRest-0, width-1-wholeRest-1)|
|10|fromTwo|5|652/1113 (width-10-fromTwo-1, width-10-fromTwo-3)|35/95 (width-10-fromTwo-1, width-10-fromTwo-3)|
|10|fracAdd|5|2147/2960 (width-10-fracAdd-3, width-10-fracAdd-4)|148/208 (width-10-fracAdd-1, width-10-fracAdd-4)|
|10|fracSub|5|1767/2758 (width-10-fracSub-0, width-10-fracSub-2)|107/214 (width-10-fracSub-0, width-10-fracSub-2)|
|10|fracMul|5|1380/2561 (width-10-fracMul-3, width-10-fracMul-4)|69/206 (width-10-fracMul-3, width-10-fracMul-4)|
|10|fracDiv|5|1436/3248 (width-10-fracDiv-0, width-10-fracDiv-2)|75/252 (width-10-fracDiv-0, width-10-fracDiv-2)|
|10|fracCmp|5|666/731 (width-10-fracCmp-2, width-10-fracCmp-0)|48/50 (width-10-fracCmp-2, width-10-fracCmp-0)|
|10|wholeRest|5|732/1096 (width-10-wholeRest-0, width-10-wholeRest-4)|67/101 (width-10-wholeRest-0, width-10-wholeRest-4)|
|100|fromTwo|5|3088/5985 (width-100-fromTwo-1, width-100-fromTwo-3)|35/545 (width-100-fromTwo-1, width-100-fromTwo-3)|
|100|fracAdd|5|42479/75596 (width-100-fracAdd-3, width-100-fracAdd-4)|1048/1558 (width-100-fracAdd-1, width-100-fracAdd-4)|
|100|fracSub|5|39039/55152 (width-100-fracSub-0, width-100-fracSub-2)|647/1564 (width-100-fracSub-0, width-100-fracSub-2)|
|100|fracMul|5|27792/44441 (width-100-fracMul-3, width-100-fracMul-4)|429/1556 (width-100-fracMul-3, width-100-fracMul-4)|
|100|fracDiv|5|28040/61094 (width-100-fracDiv-0, width-100-fracDiv-1)|435/1685 (width-100-fracDiv-0, width-100-fracDiv-2)|
|100|fracCmp|5|23046/23651 (width-100-fracCmp-2, width-100-fracCmp-0)|408/410 (width-100-fracCmp-2, width-100-fracCmp-0)|
|100|wholeRest|5|3090/5854 (width-100-wholeRest-0, width-100-wholeRest-4)|247/551 (width-100-wholeRest-0, width-100-wholeRest-4)|

## decimal digits
|Digits|Operation|n|W min/max (case IDs)|C min/max (case IDs)|
|---|---|---:|---|---|
|1|fromTwo|3|424/504 (decimal-1-fromTwo-2, decimal-1-fromTwo-0)|35/47 (decimal-1-fromTwo-1, decimal-1-fromTwo-0)|
|1|fracAdd|3|876/1131 (decimal-1-fracAdd-2, decimal-1-fracAdd-0)|76/88 (decimal-1-fracAdd-2, decimal-1-fracAdd-0)|
|1|fracSub|3|934/1114 (decimal-1-fracSub-0, decimal-1-fracSub-2)|68/95 (decimal-1-fracSub-0, decimal-1-fracSub-2)|
|1|fracMul|3|841/1200 (decimal-1-fracMul-2, decimal-1-fracMul-0)|65/96 (decimal-1-fracMul-2, decimal-1-fracMul-0)|
|1|fracDiv|3|750/1075 (decimal-1-fracDiv-0, decimal-1-fracDiv-1)|49/82 (decimal-1-fracDiv-0, decimal-1-fracDiv-1)|
|1|fracCmp|3|234/333 (decimal-1-fracCmp-2, decimal-1-fracCmp-0)|18/24 (decimal-1-fracCmp-2, decimal-1-fracCmp-0)|
|1|wholeRest|3|395/641 (decimal-1-wholeRest-2, decimal-1-wholeRest-1)|43/63 (decimal-1-wholeRest-2, decimal-1-wholeRest-1)|
|10|fromTwo|3|1340/2180 (decimal-10-fromTwo-1, decimal-10-fromTwo-2)|35/174 (decimal-10-fromTwo-1, decimal-10-fromTwo-2)|
|10|fracAdd|3|10110/11561 (decimal-10-fracAdd-1, decimal-10-fracAdd-0)|385/585 (decimal-10-fracAdd-1, decimal-10-fracAdd-2)|
|10|fracSub|3|7006/11476 (decimal-10-fracSub-0, decimal-10-fracSub-2)|248/691 (decimal-10-fracSub-0, decimal-10-fracSub-2)|
|10|fracMul|3|6820/9084 (decimal-10-fracMul-1, decimal-10-fracMul-2)|447/561 (decimal-10-fracMul-1, decimal-10-fracMul-2)|
|10|fracDiv|3|5394/9975 (decimal-10-fracDiv-0, decimal-10-fracDiv-1)|169/569 (decimal-10-fracDiv-0, decimal-10-fracDiv-2)|
|10|fracCmp|3|3165/3693 (decimal-10-fracCmp-2, decimal-10-fracCmp-0)|138/144 (decimal-10-fracCmp-2, decimal-10-fracCmp-0)|
|10|wholeRest|3|1296/1729 (decimal-10-wholeRest-2, decimal-10-wholeRest-1)|107/154 (decimal-10-wholeRest-2, decimal-10-wholeRest-1)|
|100|fromTwo|3|9210/16708 (decimal-100-fromTwo-1, decimal-100-fromTwo-2)|35/1370 (decimal-100-fromTwo-1, decimal-100-fromTwo-2)|
|100|fracAdd|3|489915/703950 (decimal-100-fracAdd-2, decimal-100-fracAdd-0)|3375/5369 (decimal-100-fracAdd-1, decimal-100-fracAdd-2)|
|100|fracSub|3|360915/500789 (decimal-100-fracSub-0, decimal-100-fracSub-2)|2042/6372 (decimal-100-fracSub-0, decimal-100-fracSub-2)|
|100|fracMul|3|258794/377529 (decimal-100-fracMul-1, decimal-100-fracMul-2)|4035/5046 (decimal-100-fracMul-1, decimal-100-fracMul-2)|
|100|fracDiv|3|247130/588170 (decimal-100-fracDiv-0, decimal-100-fracDiv-1)|1365/5353 (decimal-100-fracDiv-0, decimal-100-fracDiv-2)|
|100|fracCmp|3|228671/233385 (decimal-100-fracCmp-2, decimal-100-fracCmp-0)|1334/1340 (decimal-100-fracCmp-2, decimal-100-fracCmp-0)|
|100|wholeRest|3|8887/11130 (decimal-100-wholeRest-2, decimal-100-wholeRest-1)|705/1051 (decimal-100-wholeRest-2, decimal-100-wholeRest-1)|

