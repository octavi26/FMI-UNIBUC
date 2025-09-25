if __name__ == "__main__":
    fin = open("exemplu.in", "r")

    L = [x for x in fin.read().split()]
    
    D = {}
    for x in L:
        if x in D:
            D[x] = D[x] + 1
        else:
            D[x] = 1

    D2 = { x[1] : [] for x in sorted(D.items(), key = lambda x: -x[1]) }

    for x in D:
        D2[D[x]].append(x.lower())

    for i in D2:
        D2[i].sort()
        print("Frecventa: ", i, ": ", sep="", end="")
        print(*D2[i], sep=", ")
