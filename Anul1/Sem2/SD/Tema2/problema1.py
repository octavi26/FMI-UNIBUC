# Solutia Problemei:
#
# Algoritmul extrage elementele din stiva si le pune in stiva auxiliara
# memorand care este valoarea maxima. Dupa asta, valoarea maxima este plasata
# la baza stivei initiale, unde ar trebui sa fie, fiind maxima, iar apoi
# se muta si restul elementelor deasupra ei, avand grija sa nu se mute de 2 
# ori valoarea maxima. Acest pas se repeta si pentru celelalte N-1 valori din
# stiva, determinandu se maximul si plasandu-l in stiva originala deasupra
# maximului precedent. Tot asa pana stiva determina fiecare maxim si ordoneaza elementele.
#
# Complexitae timp: O(N^2) -> Se determina N maxime iar pentru fiecare este necesara o
#                             parcurgere completa a stivei

if __name__ == "__main__":
    Stack = []
    StackAux = []
    for x in [int(y) for y in input().split()]:
        Stack.append(x)
    n = len(Stack)

    for pippo in range(n):
        # Extragem maximul
        mx = Stack[-1]
        for i in range(n):
            top = Stack.pop()
            StackAux.append(top)
            if top > mx:
                mx = top
        
        # Adaugam maximul ca cel mai de jos element in stiva
        Stack.append(mx)

        # Mutam inapoi elementele din stiva auxiliara in stiva initiala, fara a muta si maximul
        ok = False
        for i in range(n):
            top = StackAux.pop()
            if top != mx or ok == True:
                Stack.append(top)
            if top == mx:
                ok = True

        # scadem dimensiunea stivei pentru ca nu ne mai intereseaza ce am pus deja pe prima pozitie
        n -= 1

    print(Stack)