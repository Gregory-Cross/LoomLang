# Scale measurements (exact whole records or explicitly capped prefixes)

| n | arm | observer | ending | W/C | lines | bytes | seconds | under 200 MB |
|---:|---|---|---|---|---:|---:|---:|---|
|5|old|ordinary|healthy|24,442 / 1,709|4,628|11,832,629|0.378|yes|
|5|old|linked-exact|healthy|24,442 / 1,709|4,628|11,851,223|0.362|yes|
|5|new|ordinary|healthy|1,953 / 126|277|731,275|0.032|yes|
|5|new|linked-exact|healthy|1,953 / 126|277|732,465|0.037|yes|
|9|old|ordinary|healthy|82,561 / 6,244|13,670|35,151,729|1.092|yes|
|9|old|linked-exact|healthy|82,561 / 6,244|13,670|35,206,491|1.080|yes|
|9|new|ordinary|healthy|639,105 / 122,873|5,568|15,377,836|0.703|yes|
|9|new|linked-exact|healthy|639,105 / 122,873|5,568|15,400,190|0.551|yes|
|17|old|ordinary|healthy|672,423 / 56,131|96,742|243,508,817|7.612|no|
|17|old|linked-exact|healthy|672,423 / 56,131|96,742|243,895,867|7.335|no|
|17|new|ordinary|healthy|8,134 / 625|654|1,826,866|0.080|yes|
|17|new|linked-exact|healthy|8,134 / 625|654|1,829,564|0.082|yes|
|25|old|ordinary|CAP: prefix|1,601,219 / 138,764; prefix only|214,253|536,870,913|16.063|no|
|25|old|linked-exact|CAP: prefix|1,598,774 / 138,527; prefix only|213,909|536,870,913|16.700|no|
|25|new|ordinary|healthy|853,678 / 150,678|16,886|44,257,687|1.483|yes|
|25|new|linked-exact|healthy|853,678 / 150,678|16,886|44,325,313|2.251|yes|
|42|old|ordinary|CAP: prefix|1,924,332 / 180,658; prefix only|206,696|536,870,913|17.194|no|
|42|old|linked-exact|CAP: prefix|1,921,646 / 180,426; prefix only|206,348|536,870,913|23.816|no|
|42|new|ordinary|healthy|1,162,429 / 190,657|28,768|73,844,767|2.293|yes|
|42|new|linked-exact|healthy|1,162,429 / 190,657|28,768|73,959,921|2.543|yes|

## Ten flips (original final-graph coordinates, 0–41; witness coordinates in the original circle, 1–42)

| flip | exact red / blue five-sets | returned | witness | W/C | bytes | seconds |
|---|---:|---|---|---|---:|---:|
|0-1|0 / 8|ramsey.2(1126)|[1, 2, 5, 6, 10]|621,118 / 121,758|12,872,978|0.493|
|0-3|15 / 0|ramsey.1(16777246)|[1, 2, 3, 4, 24]|619,602 / 121,522|12,684,164|0.452|
|10-31|3 / 0|ramsey.1(6442454528)|[9, 10, 11, 31, 32]|573,697 / 111,678|11,386,295|0.462|
|37-38|0 / 2|ramsey.2(851477266432)|[30, 33, 34, 38, 39]|1,071,373 / 182,104|61,783,106|2.051|
|1-40|0 / 0|ramsey.0(⟨⟩)|—|1,245,116 / 207,696|77,450,766|2.654|
|19-22|0 / 0|ramsey.0(⟨⟩)|—|1,214,988 / 198,963|77,885,396|2.567|
|21-22|0 / 0|ramsey.0(⟨⟩)|—|1,219,657 / 200,159|78,575,696|2.985|
|30-31|0 / 0|ramsey.0(⟨⟩)|—|1,233,796 / 202,442|78,581,156|2.710|
|31-32|0 / 0|ramsey.0(⟨⟩)|—|1,235,171 / 202,746|78,581,757|2.754|
|0-17|4 / 0|ramsey.1(6442713094)|[1, 2, 18, 31, 32]|636,648 / 125,477|12,699,561|0.522|

## Malformed representation controls

|name|return|bytes|seconds|
|---|---|---:|---:|
|wrong-row|truth.0(⟨⟩)|382,486|0.027|
|duplicate|truth.0(⟨⟩)|480,257|0.034|
|reversed|truth.0(⟨⟩)|236,605|0.015|
|wide-live|truth.0(⟨⟩)|105,878|0.010|

The 34 launched offers were frozen in PLAN.json. 30 completed with the expected mathematical result; 4 old runs reached the 512 MiB stream cap (cap+1 bytes observed); no elapsed-time limit was reached. Each incomplete digest/line count/paid pair is a prefix, not a final quote. Complete whole bytes are hashed, not retained. Wall seconds are one run each, not medians or broad speed claims. RSS is measured process peak, not logical live construction.
