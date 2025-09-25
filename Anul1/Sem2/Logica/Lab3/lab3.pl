palindrom(L) :- reverse(L, L2), L == L2.

not(xinL([], X)).
xinL([Head|Tail], X) :- Head == X.
xinL([Head|Tail], X) :- xinL(Tail, X).

remove_duplicates([Head|Tail], [RezultHead|ResultTail]) :- xinL(Tail, Head)