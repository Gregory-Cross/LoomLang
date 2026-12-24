# Exact logical formula and actual reference runs

|Case|Formula W/C|Actual paid W/C|Record bytes|Seconds|Result/status|
|---|---:|---:|---:|---:|---|
|sample17|2,376/167|2,376/167|975,161|0.040|1|
|sample97|3,760/277|3,760/277|1,195,402|0.051|1|
|wrong-a|2,289/151|2,289/151|974,248|0.040|0|
|wrong-k|980/59|980/59|578,185|0.027|0|
|zero-e|867/46|867/46|582,121|0.035|0|
|wrong-n|970/57|970/57|577,639|0.023|0|
|p50|9,163,534/119,983|9,163,534/119,983|16,059,774|1.923|1|
|p100|73,074,319/487,567|73,074,319/487,567|32,593,763|12.474|1|
|p200|584,831,793/1,966,431|PREFIX 375,027,077/1,312,535|44,147,161|60.006|time cap 60s|
|p300|1,971,785,861/4,430,671|PREFIX 381,658,279/946,858|21,910,976|60.005|time cap 60s|

8/10 actual runs complete, all eight complete exact pair matches. 200/300 are time-cap prefixes; formula gives exact logical price for complete uninterrupted finite Value, not actual paid at cap. Four wrong inputs complete 0. All four definition mutant pairs separately complete with predicted healthy0/mutant1. Sample17 with exact pair returned1; one below work or construction produced the respective shortage projection.
