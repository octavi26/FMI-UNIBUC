def insereaza_legatura(D, pereche1, pereche2, culoare, legatura):
    if pereche1 in D and pereche2 in D[pereche1]:
        return False

    if pereche1 in D:
        D[pereche1][pereche2] = (culoare, legatura)
    else:
        D[pereche1] = {pereche2: (culoare, legatura)}

    if pereche2 in D:
        D[pereche2][pereche1] = (culoare, legatura)
    else:
        D[pereche2] = {pereche1: (culoare, legatura)}

    return True

def vecini(D, *perechi):
    A = set(list(D.keys()))

    for pereche in perechi:
        A = A & set(D[pereche].keys())

    print(sorted(list(A), key=lambda t: -t[1]))

def afiseaza(D):
    L = set([])
    for pereche1 in D:
        for pereche2 in D[pereche1]:
            culoare = D[pereche1][pereche2][0]
            legatura = D[pereche1][pereche2][1]
            pereche1N = "[{},{}]".format(pereche1[0], pereche1[1])
            pereche2N = "[{},{}]".format(pereche2[0], pereche2[1])
            line = "{} {} {} {}".format(min(pereche1N, pereche2N), max(pereche1N, pereche2N), culoare, legatura)
            L.add(line)
    print(*L, sep="\n")

if __name__ == "__main__":
    fin = open("legaturi.in", "r")
    D = {}
    for line in fin:
        pereche1 = (int(line[1:line.find(",")]), int(line[line.find(",") + 1: line.find("]")]))
        pereche2 = (int(line[line.rfind("[") + 1:line.rfind(",")]), int(line[line.rfind(",") + 1: line.rfind("]")]))
        culoare = line[line.rfind("]") + 2:][:line[line.rfind("]") + 2:].find(" ")]
        legatura = line[line.rfind("]") + 2:].strip()[line[line.rfind("]") + 2:].find(" ") + 1:]
        # print(f"{pereche1}, {pereche2}, {culoare}, {legatura}.")

        try:
            D[pereche1][pereche2] = (culoare, legatura)
        except:
            D[pereche1] = {pereche2: (culoare, legatura)}

        try:
            D[pereche2][pereche1] = (culoare, legatura)
        except:
            D[pereche2] = {pereche1: (culoare, legatura)}

    insereaza_legatura(D, (1,3), (2,7), "negru", "legatua noua")
    afiseaza(D)
    vecini(D, (2, 7), (1, 2))
    