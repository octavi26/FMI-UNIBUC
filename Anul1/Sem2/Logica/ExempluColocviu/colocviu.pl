lista_puncte([], _, []).
lista_puncte([punct(X, Y)|T], Val, [punct(X, Y)|RT]) :- Y>Val, lista_puncte(T, Val, RT).
lista_puncte([punct(_, Y)|T], Val, R) :- Y=<Val, lista_puncte(T, Val, R).

dropN(L, R, N) :- append(R, L1, L), length(L1, N).

rmdn(Phi, Phi) :- atom(Phi).
rmdn(non(Phi), non(Phi)) :- atom(Phi).
rmdn(non(non(Phi)), Psi) :- rmdn(Phi, Psi).
rmdn(non(si(Phi, Psi)), non(R)) :- rmdn(si(Phi, Psi), R).
rmdn(non(sau(Phi, Psi)), non(R)) :- rmdn(sau(Phi, Psi), R).
rmdn(non(imp(Phi, Psi)), non(R)) :- rmdn(imp(Phi, Psi), R).
rmdn(si(Phi, Psi), si(R1, R2)) :- rmdn(Phi, R1), rmdn(Psi, R2).
rmdn(sau(Phi, Psi), sau(R1, R2)) :- rmdn(Phi, R1), rmdn(Psi, R2).
rmdn(imp(Phi, Psi), imp(R1, R2)) :- rmdn(Phi, R1), rmdn(Psi, R2).