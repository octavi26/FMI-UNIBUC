# Solutia Problemei:
#
# Algoritmul transforma valorile de 0 in -1 pentru a face apoi sume partiale.
# Observam ca aceste sume partiale reprezinta de fapt care valoare este
# majoritara pana la momentul respectiv. Pentru a determina o secventa in
# care zerourile sunt egale cu unurile ne intereseaza o secventa care incepe
# si se termina cu aceeasi valoare in modul dar cu semn opus. Folosim un vector
# caracteristic de frecventa pentru a vedea cand a aparut fiecare valoare prima
# oara. Astfel pentru fiecare valoare, secventa maxima care se termina cu aceea
# este ce care incepe cu prima aparitie a opusului ei. Adaug faptul ca o secventa
# poate incepe de la inceput si sa se termine cu un 0, astfel, "prima" aparitie
# a unui 0 este -1. 
#
# Complexitae timp: O(N) -> Se parcurg elementele o singura data pentru a determina
#                           solutia, iar la fiecare pas se folosesc doar operatii in O(1)

if __name__ == "__main__":
    L = [int(x) for x in input().split()]
    L = [1 if x == 1 else -1 for x in L]
    S = [L[0]]
    D = {}
    for i in range(1, len(L)):
        S.append(S[i - 1] + L[i])

    lenMax = 0
    D[0] = -1
    for i in range(len(S)):
        x = S[i]
        if x not in D:
            D[x] = i
        
        if -x in D:
            lenMax = max(lenMax, i - D[-x])

    print(lenMax)