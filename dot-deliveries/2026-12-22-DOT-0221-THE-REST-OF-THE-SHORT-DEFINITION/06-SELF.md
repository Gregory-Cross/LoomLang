# Stage 6 — whole-result self call

New: replacement continuation with original creator and latest incoming
vector, no added event. SOURCE E3 65,69,71; MATCH 19; CALL 27–33.
A self-call in whole-result position through root, let body or selected
continuation pays like any written call; after affordability and Commit
transfer all arguments simultaneously into a fresh activation of same
definition; leave physical call depth unchanged. Do not replace an
enclosing required argument/initializer/subject continuation. Keep creator
for returned caller-site origin and latest incoming call for failure.
A paid replacement preserves prior visits and all argument assignments.
Earlier change: rule 15's callee dispatch is a trampoline. Rule 16/analysis
propagates whole-result marker only into the forwarding body.
CHOSEN: logical tail rows record activation identities and creator/incoming;
physical frame release and depth bounds need actual access evidence. A
recursive f(x)=case x ... self-call differs from f(x)=tuple(self-call(...)):
only first can replace its activation. E3 counted loop syntax is expressly
excluded; do not infer its separate tariff from self-calls.
