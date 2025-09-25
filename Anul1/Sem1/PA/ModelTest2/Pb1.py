if __name__ == "__main__":
    fin = open("matrice.in", "r")
    fout = open("matrice.out", "w")

    L = [ [ int(x) for x in y.strip().split() ] for y in fin.readlines() ]

    for i in range(len(L)):
        x = max(L[i])
        L[i].remove(x)
        x = max(L[i])
        L[i].remove(x)

    for x in L:
        print(*x, file=fout)