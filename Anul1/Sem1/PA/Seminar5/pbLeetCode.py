if __name__ == "__main__":
    fin = open("data.txt", "r")
    s = input()
    v = [int(x) for x in s[1:len(s) - 1].split(",")]

    vs = []
    for i in range(len(v)):
        vs.append( (v[i], i) )
    vs.sort()

    intervale = []
    smen = []
    for i in range(2 * len(v) + 1):
        intervale.append(0)
        smen.append(0)

    for i in range(len(vs)):
        a = min( i, vs[i][1] )
        b = max( i, vs[i][1] )
        if a == b:
            intervale[2 * a] += 1
        else:
            smen[2 * a] += 1
            smen[2 * b] -= 1

    opened = 0
    for i in range(2 * len(v)):
        opened += smen[i]
        intervale[i] += opened

    ct = 0
    for i in range(1, 2 * len(v) + 1):
        if intervale[i] == 0 and intervale[i - 1] != 0:
            ct += 1
    print(ct)
