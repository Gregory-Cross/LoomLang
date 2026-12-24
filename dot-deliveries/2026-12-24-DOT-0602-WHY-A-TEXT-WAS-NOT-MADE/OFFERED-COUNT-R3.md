Page reinspection: contract36 bound100k *reserved* grounds only.
Offered/literal root visits≤100k, but each case can give two grounds.
A chain of50,001 distinct faulty cases ending in one natural has
50,002 visits and100,002 grounds, lawful exact MULTI count. The
initial implementation incorrectly shared the reserved saturation
threshold with offered roots (would refuse instead of exact count).
R3 separate source, no active panel code overwritten; cap each
subtree ground count at2*LIMIT+1, enough for at most two grounds per
offered visited case, independent reserved threshold remains100k.
Add exact witness below (data-only, no compiler target execution).
Repeat any earlier comparisons only in separately labelled panel.
