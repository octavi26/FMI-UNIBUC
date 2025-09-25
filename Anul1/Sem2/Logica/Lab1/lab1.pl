female(mary).
female(sandra).
female(juliet).
female(lisa).
male(peter).
male(paul).
male(dony).
male(bob).
male(harry).
parent(bob, lisa).
parent(bob, paul).
parent(bob, mary).
parent(juliet, lisa).
parent(juliet, paul).
parent(juliet, mary).
parent(peter, harry).
parent(lisa, harry).
parent(mary, dony).
parent(mary, sandra).

father_of(Father, Child) :- male(Father), parent(Father, Child).
mother_of(Mother, Child) :- female(Mother), parent(Mother, Child).

grandfather_of(Grandfather, Child) :- male(Grandfather), parent(Grandfather, X), parent(X, Child).
grandmother_of(Grandmother, Child) :- female(Grandmother), parent(Grandmother, X), parent(X, Child).

sister_of(Sister, Person) :- female(Sister), father_of(X, Person), father_of(X, Sister), Sister \== Person.
brother_of(Brother, Person) :- male(Brother), father_of(X, Person), father_of(X, Brother), Brother \== Person.

aunt_of(Aunt,Person) :- female(Aunt), sister_of(Aunt, X), parent(X, Person).
uncle_of(Uncle,Person) :- male(Aunt), brother_of(Uncle, X), parent(X, Person).

person(X) :- female(X).
person(X) :- male(X).

not_parent(X,Y) :- person(X), person(Y), \+ parent(X,Y).


