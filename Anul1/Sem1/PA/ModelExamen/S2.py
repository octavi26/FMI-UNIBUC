if __name__ == "__main__":
    fin = open("data.in")

    n = int(fin.readline())
    g = float(fin.readline())
    L = [float(x.strip()) for x in fin.readlines()]
    L = [(L[i], i + 1) for i in range(len(L))]
    L.sort()
    print(*L)
    
    ct = 0
    sol = []
    i = 0
    while i < len(L) - 1:
        if L[i + 1][0] - L[i][0] <= g:
            ct += 1
            sol.append("{} + {}".format(L[i][1], L[i + 1][1]))
            i += 1
        i += 1

    print(ct, *sol, sep="\n")
