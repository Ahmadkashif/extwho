parent(ann, bob).
parent(bob, cid).

grandparent(X, Z) :-
    parent(X, Y),
    parent(Y, Z).

:- initialization(main).
main :- grandparent(ann, W), write(W), nl.
