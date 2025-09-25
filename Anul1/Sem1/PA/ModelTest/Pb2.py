def read(fin):
    return [ [int(y) for y in x.strip().split()] for x in fin.readlines() ]

def extended(N):
    M = N
    for line in M:
        line.append(sum(line))
    n = len(M)
    newLine = []
    for j in range(n + 1):
        s = 0
        for i in range(n):
            s += M[i][j]
        newLine.append(s)
    M.append(newLine)
    return N


if __name__ == "__main__":
    fin = open("matrice.in", "r")
    fout = open("matrice.out", "w")
    M = extended(read(fin))

    n = len(M)
    for i in range(n):
        for j in range(n):
            fout.write(str(M[i][j]) + " ")
        fout.write("\n")
    fout.write("\n")

    for i in range(n):
        fout.write(str(M[i][i]) + " ")
    for i in range(n):
        fout.write(str(M[i][n - i - 1]) + " ")
    for i in range(n):
        for j in range(n):
            if i != j and j != n - i - 1:
                fout.write(str(M[i][j]) + " ")