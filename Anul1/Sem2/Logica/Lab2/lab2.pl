distance((X, Y), (A, B), DISTANTA) :- DISTANTA is sqrt((X-A)**2 + (Y-B)**2).

fib(0, 1).
fib(1, 1).
fib(N, X) :- N > 1, N1 is N - 1, fib(N1, Y), N2 is N - 2, fib(N2, Z), X is Y + Z.

line(0, S).
line(N, S) :- N > 0, write(S), N1 is N - 1, line(N1, S).

rect(0, M, S).
rect(N, 0, S).
rect(N, M, S) :- N > 0, M > 0, line(M, S), nl, N1 is N - 1, rect(N1, M, S). 

square(N, S) :- rect(N, N, S).

all_a([a]).
all_a([a|TAIL]) :- all_a(TAIL).

all_b([b]).
all_b([b|TAIL]) :- all_b(TAIL).

trans_a_b(L1,L2) :- all_a(L1), all_b(L2), length(L1, Len1), length(L2, Len2), Len2 == Len1.

scalarMult(X, [], []).
scalarMult(X, [Head|Tail], [ResultHead|ResultTail]) :- ResultHead is Head * X, scalarMult(X, Tail, ResultTail).

dot([], L, 0).
dot(L, [], 0).
dot([Head1|Tail1], [Head2|Tail2], Result) :- dot(Tail1, Tail2, Dot), Result is Dot + Head1 * Head2.

max([], -1).
max([X|TAIL], Result) :- max(TAIL, Max), X >= Max, Result is X.
max([X|TAIL], Result) :- max(TAIL, Max), X <  Max, Result is Max.
