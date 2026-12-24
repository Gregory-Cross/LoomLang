# What does it mean to be holding something during a computation?

An edition may someday promise a bound on how much logical information a run holds at once. Here we are only comparing possible measures on successful E4 computations. No limit is being enforced, and nothing changes the answer or the work/construction payment.

Count each formed value's logical cells once while at least one owner holds it; count its reachable formed parts once too. A natural contributes its binary digits, a tuple its header and field places, and a case its header and payload place. Input and literal catalogue values contribute zero to this proposed measure. For a reached operation, consider the held value cells and unfinished calls, plus the cells the immediate operation asks to form. A call adds a logical waiting obligation when it still has a continuation.

Three decisions, independently:

1. A definition whose entire remaining expression is a call to another definition: keep the logical caller until result, or treat this as a final transfer whose caller is no longer counted? The existing self-jump rule is unchanged.
2. Count a binding for its whole lexical scope, or only while its value can still be read in the remaining computation? Explain the difference between what *could* still be read before a branch is chosen and what the finished run actually did read.
3. Count each held name/operand position of genuinely waiting calls, or count only their reachable values and unfinished calls? A value reached twice still contributes cells once either way.

These yield eight candidate measurements. None counts physical heap bytes, machine stack bytes, record buffer bytes or process memory. Each of those is a different empirical quantity. It would be a mistake to infer a physical bound from any of these logical counts.

Small paper examples:
- make one two-field tuple from two known input naturals, then use the same tuple twice in a result;
- compute the sum 1+2+3 by a recursive mathematical definition that needs to add each returned result;
- read a formed number in a comparison and subsequently form a tuple of small, independent quantities.

Which three choices would you pick? Give the reason in ordinary terms, and state one real drawback. We are not changing a program's execution or resource settings.
