# Measured binary price panel

Ranges are **observed minima–maxima** over frozen finite same-width magnitude samples and all signs (where relevant). Work and construction extrema may be different inputs. Plain is magnitude-only, with same dispatch and extraction; negate is truncated 0−a, not equivalent to signed negate. Conversion/abs natural baseline identity. No universal optimum/cost guarantee at 10/100 digits. Parent start identifies exact paired plain row, reused once per unique magnitude pair. All paid quotes include dispatcher and actual library/helper calls, observer ordinary.

| width | op | signed offers | distinct plain offers | signed W min–max | signed C min–max | plain W min–max | plain C min–max | paired signed−plain W min–max | paired C delta min–max |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
|1|fromNat|2|2|49–49|4–4|44–44|2–2|5–5|2–2|
|1|negate|3|2|78–104|6–8|94–94|5–5|-16–10|1–3|
|1|abs|3|2|101–101|6–6|98–98|6–6|3–3|0–0|
|1|add|9|4|163–217|11–15|153–153|9–10|10–64|2–6|
|1|subtract|9|4|208–288|15–21|186–186|11–11|22–102|4–10|
|1|multiply|9|4|254–280|15–17|244–244|13–13|10–36|2–4|
|1|compare|9|4|243–268|14–16|263–263|16–16|-20–5|-2–0|
|1|dividePositive|3|2|344–396|26–30|318–318|21–21|26–78|5–9|
|10|fromNat|3|3|58–58|4–4|44–44|2–2|14–14|2–2|
|10|negate|6|3|87–124|6–8|125–125|5–5|-38–-1|1–3|
|10|abs|6|3|101–101|6–6|98–98|6–6|3–3|0–0|
|10|add|36|9|226–332|13–23|206–206|19–19|20–126|-6–4|
|10|subtract|36|9|280–423|17–29|239–239|11–19|41–184|6–18|
|10|multiply|36|9|477–529|33–36|449–449|31–32|28–80|2–4|
|10|compare|36|9|243–312|14–16|307–307|16–16|-64–5|-2–0|
|10|dividePositive|18|9|443–616|26–49|417–417|21–30|26–199|5–20|
|100|fromNat|3|3|148–148|4–4|44–44|2–2|104–104|2–2|
|100|negate|6|3|177–316|6–8|407–407|5–5|-230–-91|1–3|
|100|abs|6|3|101–101|6–6|98–98|6–6|3–3|0–0|
|100|add|36|9|778–1358|13–113|668–668|109–109|110–690|-96–4|
|100|subtract|36|9|922–1641|17–119|701–701|11–109|221–940|6–108|
|100|multiply|36|9|11481–11725|213–216|11273–11273|211–212|208–452|2–4|
|100|compare|36|9|243–684|14–16|679–679|16–16|-436–5|-2–0|
|100|dividePositive|18|9|1289–2116|26–229|1263–1263|21–120|26–853|5–110|
