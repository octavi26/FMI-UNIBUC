if __name__ == "__main__":
    fin = open("data.txt", "r")
    lg = int(fin.readline())
    L = [ [int(y) for y in x.split()] for x in fin.readlines()]

    v = [0]
    for x in L:
        a = x[0]
        b = x[1]
        if a not in v:
            v.append(a)
        if b not in v:
            v.append(b)
    v.append(lg)
    v.sort()

    Map = {}
    for i in range(len(v)):
        Map[v[i]] = i

    Sosea = []
    Smen = []
    for i in range(Map[lg] + 1):
        Sosea.append(0)
        Smen.append(0)

    for pair in L:
        a = Map[pair[0]]
        b = Map[pair[1]]
        Smen[a] += 1
        Smen[b] -= 1

    opened = 0
    for i in range(Map[lg] + 1):
        opened += Smen[i]
        Sosea[i] = opened

    drum = 0
    last = 0
    drumRau = False
    if Sosea[0] != 0:
        drumRau = True
        print("[", v[0], ", ", sep="", end="")
    for i in range(1, Map[lg] + 1):
        if drumRau == False and Sosea[i] != 0:
            last = v[i]
            drumRau = True
            print("[", v[i], ", ", sep="", end="")
        if drumRau == True and Sosea[i] == 0:
            drum += (v[i] - last)
            drumRau = False
            print(v[i], "]", sep="")
            
    print()
    drumBun = False
    if Sosea[0] == 0:
        drumBun = True
        print("(", v[0], ", ", sep="", end="")
    for i in range(1, Map[lg] + 1):
        if drumBun == False and Sosea[i] == 0:
            drumBun = True
            print("(", v[i], ", ", sep="", end="")
        if drumBun == True and Sosea[i] != 0:
            drumBun = False
            print(v[i], ")", sep="")
        if drumBun == True and i == Map[lg]:
            drumBun = False
            print(v[i], ")", sep="")


    print()
    print(int(drum*100/lg), "%", sep="")