def Pozitii(L, Verify):
    pozitii = []
    i = -1
    for x in L:
        i += 1
        if Verify(x) == True:
            pozitii.append(i)
    return pozitii

def StrictPozitiv(x):
    if x <= 0:
        return False
    else:
        return True
    
def SemnDePunctuatie(x):
    if x in ".,;:?&!'\"":
        return True
    else:
        return False

def F(x):
    n1, s1 = 0, 0
    while x != 0:
        n1 += 1
        s1 += x%10
        x //= 10
    if n1 != n or s1 != s:
        return False
    else:
        return True

if __name__ == "__main__":
    L = [1, -2, 1, 5, 0, -7, -1, 3, -10]
    print(Pozitii(L, StrictPozitiv))
    s = "'Ana, fata cea mare, are mere! Dar; si fetele: A; B; C & D?'"
    print(Pozitii(s, SemnDePunctuatie))
    #L = ["prost", "Sport", "spottr", "sff"]
    #s = "sport"
    #print(Pozitii(L, Anagrame))
    L = [123, 6, 111111, 222, 575, 223, 600]
    s = 6
    n = 3
    print(Pozitii(L, F))