def citire_matrice():
    fin = open("data.in", "r")
    return [ [int(x) for x in line.split()] for line in fin.readlines() ]

def f(M, ch, x=0, y=0):
    if ch == "c":
        for i in range(len(M)):
            M[i][x], M[i][y] = M[i][y], M[i][x]
    elif ch == "d":
        n = len(M)
        for i in range(len(M)):
            M[i][i], M[i][n - i - 1] = M[i][n - i - 1], M[i][i]

if __name__ == "__main__":
    M = citire_matrice()
    n = len(M)

    # Oglindire
    for i in range(n // 2 + 1):
        f(M, "c", i, n-i-1)
    
    # Interschumbare Diagonale
    f(M, "d")

    # Zig-Zag!
    L = []
    rever = False
    for line in M:
        if rever:
            L += reversed(line)
        else:
            L += line
        rever = not rever

    fout = open("data.out", "w")
    print(*L, sep=", ", file=fout)
    