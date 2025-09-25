# Solutia Problemei:
#
# Algoritmul parcurge lista de numere element cu element si pastreaza in variabila
# "suma", suma curenta. Daca suma este 0 inseamna ca secventa abia incepe, iar daca
# se intampla asta si elementul curent este negativ, atunci nu are sens sa incepem
# inca, deci trecep peste.  Odata inceputa o secventa, pastram intr o variabila cel
# mic numar negativ pentru sti ce numar "stergem" in secventa respectiva, pentru ca
# acesta ne incurca cel mai tare. Daca suma, chiar si cu elementul optim sters devine
# negativa atunci nu are rost sa mai continuam secventa si incepem una noua caci
# preferam sa adaugam mai departe la o suma egala cu 0 decat la una negativa.
#
# Complexitae timp: O(N) -> Se parcurg elementele o singura data pentru a determina
#                           solutia

if __name__ == "__main__":
    L = [int(x) for x in input().split()]
    suma = 0
    sumaMax = 0
    NumarSters = 0
    ok = False
    for i in range(len(L)):
        if suma == 0 and L[i] < 0:
            continue

        suma += L[i]
        if L[i] < 0 and (L[i] < NumarSters or NumarSters == 0):
            NumarSters = L[i]
        if sumaMax < suma - NumarSters:
            sumaMax = suma - NumarSters

        if suma - NumarSters <  0:
            suma = 0
            NumarSters = 0
    
    print(sumaMax)