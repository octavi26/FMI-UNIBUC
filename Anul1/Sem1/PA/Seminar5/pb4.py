def coef(i):
    if a[i] == 1 or a[i] == -1:
        return ""
    else:
        return abs(a[i])

def Afisare():
    for i in range(len(a) - 2):
        if a[i] < 0:
            print("- ", coef(i), "x^", len(a)-i-1, sep="", end=" ")
        elif a[i] > 0 and i > 0:
            print("+ ", coef(i), "x^", len(a)-i-1, sep="", end=" ")
        elif a[i] > 0:
            print(coef(i), "x^", len(a)-i-1, sep="", end=" ")

    if len(a) > 1:
        i = len(a) - 2
        if a[i] < 0:
            print("- ", coef(i), "x", sep="", end=" ")
        elif a[i] > 0 and i > 0:
            print("+ ", coef(i), "x", sep="", end=" ")
        elif a[i] > 0:
            print(coef(i), "x", sep="", end=" ")

    i = len(a) - 1
    if a[i] < 0:
        print("- ", abs(a[i]), sep="", end=" ")
    elif a[i] > 0 and i > 0:
        print("+ ", a[i], sep="", end=" ")
    elif a[i] > 0:
        print(a[i], sep="", end=" ")

if __name__ == "__main__":
    fin = open("data.txt", "r")
    x0 = int(fin.readline())
    a = [int(x) for x in fin.readline().split()]

    if x0 == 0:
        a.sort(reverse = True)
        a = [a[0]]
    elif x0 > 0:
        a.sort(reverse = True)
    else:
        a.sort(reverse = True)
        aux = []
        for i in range(len(a) // 2):
            if len(a) % 2 == 0:
                aux.append( a[len(a) - 1 - i] )
                aux.append( a[i] )
            if len(a) % 2 != 0:
                aux.append( a[i] )
                aux.append( a[len(a) - 1 - i] )

        if len(a) % 2 != 0:
            aux.append( a[len(a) // 2] )
        a = aux

    Afisare()