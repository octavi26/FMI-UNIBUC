def MyLen(s):
    numbers = [int(x) for x in s.split()]
    return len(numbers)

if __name__ == "__main__":
    fin = open("numere.in", "r")
    fout = open("numere.out", "w")
    L = [x.strip() for x in fin.readlines()]
    D = {}

    for list in L:
        numbers = [int(x) for x in list.split()]
        D[sum(numbers)] = []
    for list in L:
        numbers = [int(x) for x in list.split()]
        D[sum(numbers)].append(list)

    D = {key: val for key, val in sorted(D.items(), key = lambda ele: ele[0])}
    for s in D:
        D[s].sort(key = MyLen, reverse = True)

    for s in D:
        fout.write("Suma " + str(s) + ": \n")
        for list in D[s]:
            fout.write(list + "\n")
