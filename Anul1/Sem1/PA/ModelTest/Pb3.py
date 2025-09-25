def detaliiElev(D, nume):
    L = []
    for subject in D[nume]:
        medie = sum(D[nume][subject])/len(D[nume][subject])
        if medie < 5 or len(D[nume][subject]) <= 1:
            medie = 0
        L.append( (subject, medie) )
    L.sort(key=lambda tuple: tuple[0])
    return L

def clasament(D, *args):
    L = []
    for nume in args:
        medii = detaliiElev(D, nume)
        medie = sum([t[1] for t in medii]) / len(medii)
        for subject in medii:
            if subject[1] == 0:
                medie = 0
        L.append((nume, medie))
    L.sort(key = lambda tuple: tuple[1], reverse = True)
    return L

if __name__ == "__main__":
    fin = open("catalog.in", "r")
    D = {}
    n = int(fin.readline().strip())
    for i in range(n):
        line = fin.readline().strip()
        name = line[:line.rfind(' ')]
        m = int(line[line.rfind(' ')+1:])
        Dict = {}
        for j in range(m):
            newLine = fin.readline().strip().split(",")
            materie = newLine[0]
            note = [int(x) for x in newLine[1:]]
            Dict[materie] = note
        D[name] = Dict

    # print(detaliiElev(D, input()))
    print(clasament(D, "Alin Enache", "Ioana Matei", "Ana Maria Pop"))
