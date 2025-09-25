def palindrom(*cuvinte):
    D = {}
    vocale = "aeiouAEIOU"
    for cuvant in cuvinte:
        voc = [x for x in cuvant if x in vocale]
        cons = [x for x in cuvant if x not in vocale]
        if cuvant == "".join(reversed(list(cuvant))):
            D[cuvant] = list(set(voc)) if len(voc) > len(cons) else list(set(cons))

    return D

def f(L):
    if len(L) <= 2:
        return sum(L)
    
    k = len(L) // 3
    aux1 = L[:k]
    aux2 = L[k:2*k]
    aux3 = L[2*k:]

    return f(aux1) + f(aux2) + f(aux3)

if __name__ == "__main__":
    print(palindrom("ana", "merem", "palindrom"))
    M = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
    numere = [M[i][i]**2 for i in range(len(M))]
    print(numere)
    print(f(numere))

    #   Teorema Master
    # 
    # T(n) = 3T(n/3) + f(n)
    # f(n) = len(L) => f(n) < O(n) = O(n^1)
    # a = 3, b = 3, p = 1
    # logb(a) = log3(3) = 1 = p
    # => T(n) < O(n^p * logb(a)) = O(n)