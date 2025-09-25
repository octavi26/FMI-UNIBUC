def Afisare(Liste, x):
    for L in Liste:
        if x in L:
            print(L)

if __name__ == "__main__":
    Liste = [ [1, 4, 7, 8, 2], [10, 5, 9, 2], [9, 1, 7], [8], [1, 2, 3, 4, 5, 6, 7, 8, 9] ]
    x = int(input())
    Afisare(Liste, x)