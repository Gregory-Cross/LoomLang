# Static census (reader packet; no author proposal)

197 bound JSON files examined; 55 distinct exact canonical program-graph structures, excluding six repeated graph occurrences. Graph identity ignores pool/inputs and preserves graph names/sites; variants, historical drafts and 0613 reader/composed programs count when distinct. Static site counts are not work/record shares. Definitions of proxies: recursive = can reach self in call graph; index_proxy = recursive and contains add/sub/get/length (not proof of index loop); recursive_call = direct self call; choice_chain = ≥2 case_of in definition; pack_get_length = tuple formation, get or length; option_both = both explicit option formation and option case_of in one definition, not dataflow proof; bits = bitwise/shift sites; signed_choice = explicit choice name sign/signed/integer only (underestimates tuple and zrow encoding); read = local/literal; priced_site_proxy = potential priced op-site classes, no dynamic frequency or tariff. Overlapping columns not additive. No dynamic decomposition measured in this table; source-only generators not materialized from unexecuted code.

|origin|programs|definitions|sites|recursive_defs|index_proxy_defs|recursive_call_sites|choice_chain_defs|case_of_sites|compare_sites|pack_get_length_sites|option_make_sites|option_open_sites|option_both_defs|bit_sites|bit_defs|signed_choice_defs|read_sites|call_sites|priced_site_proxy|
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
|shelf|14|190|8473|90|89|160|119|752|413|685|0|0|0|0|0|0|5091|850|7523|
|0591|1|16|357|7|7|7|0|8|10|61|0|0|0|27|12|0|193|40|349|
|0592|5|79|2228|44|44|45|49|212|37|137|0|0|0|25|10|0|1406|269|1949|
|0595|1|12|228|1|0|6|1|6|8|14|0|0|0|17|5|0|139|35|220|
|0599|8|22|456|9|8|25|3|15|15|39|0|0|0|8|2|0|270|51|413|
|0603|4|77|4577|36|34|103|43|384|330|316|0|0|0|5|2|0|2675|442|4119|
|0604|2|17|191|5|5|5|1|9|13|1|0|0|0|11|5|0|114|26|180|
|0605|5|32|1637|16|16|27|20|124|180|109|0|0|0|11|3|0|974|135|1447|
|0612|1|8|296|3|3|5|4|22|22|11|0|0|0|10|5|0|177|32|266|
|0613|14|43|792|10|10|15|12|51|35|51|64|16|3|15|5|0|474|58|725|
|total|55|496|19235|221|216|398|252|1583|1063|1424|64|16|3|129|49|0|11513|1938|17191|
