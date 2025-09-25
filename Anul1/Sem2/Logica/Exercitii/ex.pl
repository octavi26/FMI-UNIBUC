% TEST -----------------------------------------

consec([]).
consec([_]).
consec([X1, X2|Rest]) :- X2 =:= X1 + 1, consec([X2|Rest]).

% [H1, H2|T] = [H1, H2] + T
% append(L1, L2, L3) :- L1 + L2 = L3

lista_angajati([], _, []).
lista_angajati([angajat(Nume, Salariu)|T], Val, [RH|RT]) :- Salariu > Val, RH = Nume, lista_angajati(T, Val, RT).
lista_angajati([angajat(_, Salariu)|T], Val, R) :- Salariu =< Val, lista_angajati(T, Val, R).

% FINAL ----------------------------------------

% TEST -----------------------------------------

keepN(_, [], 0).
keepN([H|T], [RH|RT], N) :- H = RH, N1 is N - 1, keepN(T, RT, N1).
%dropN(L, R, N) :- length(L, M), N1 is M - N, keepN(L, R, N1).

dropN(L, R, N) :- append(R, L1, L), length(L1, N).

rmdn(V, V) :- atom(V).
rmdn(non(V), non(V)) :- atom(V).

rmdn(non(non(Phi)), Psi) :- rmdn(Phi, Psi).
rmdn(non(si(Phi, Psi)), non(R)) :- rmdn(si(Phi, Psi), R).
rmdn(non(sau(Phi, Psi)), non(R)) :- rmdn(sau(Phi, Psi), R).
rmdn(non(imp(Phi, Psi)), non(R)) :- rmdn(imp(Phi, Psi), R).

rmdn(si(Phi, Psi), si(R1, R2)) :- rmdn(Phi, R1), rmdn(Psi, R2).
rmdn(sau(Phi, Psi), sau(R1, R2)) :- rmdn(Phi, R1), rmdn(Psi, R2).
rmdn(imp(Phi, Psi), imp(R1, R2)) :- rmdn(Phi, R1), rmdn(Psi, R2).
