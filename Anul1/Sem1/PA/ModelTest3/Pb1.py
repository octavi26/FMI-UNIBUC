def citire_numere():
    fin = open("data.txt", "r")
    return [ [ int(x) for x in line.split() ] for line in fin.readlines() ]

def K(x):
    ct = 0
    for line in M:
        if x in line:
            ct += 1

    return ct

def insereaza_zerouri(M, x):
    for i in range(len(M)):
        j = 0
        while j < len(M[i]):
            if M[i][j] % (x + i) == 0:
                M[i] = M[i][:j + 1] + [0] + M[i][j + 1:]
                j += 1
            j += 1

    for line in M:
        if len([x for x in line if x == 0]) == len(line) / 2:
            M.remove(line)

M = citire_numere()
# k = int(input("k = "))
k = 3
L = []
for line in M:
    for x in line:
        if K(x) >= k:
            L.append(x)

L = sorted([x for x in set(L)], reverse=True)
print(L)

insereaza_zerouri(M, 2)
print(*M, sep="\n")

