def Sale(Carti):
    for carte in Carti:
        if carte[2] < 2000:
            carte[3] = carte[3] * 0.8

def an(carte):
    return -carte[2], carte[0]

def nrAutori(carte):
    return len(carte[1]), -carte[3]

def autor(carte):
    return carte[1][0][carte[1][0].find(" ") + 1:], carte[1][0][:carte[1][0].find(" ")], carte[0], carte[3]

if __name__ == "__main__":
    Carti = [ ["Marea Incercare", ["I Marius"], 2005, 100],
              ["Tot ce nu ti-am spus", ["A Nana", "B Nechita"], 1999, 100],
              ["Memorii", ["C Stefan", "C Stefanescu", "C Stefanoi"], 2015, 50],
              ["Totul despre Tot", ["S Marius", "S Alis"], 1969, 50],
              ["Aventuri", ["R Diana"], 2005, 120] ]
    Sale(Carti)

    Carti.sort(key = an)
    print("--------------------------------")
    for carte in Carti:
        print(carte)

    Carti.sort(key = nrAutori)
    print("--------------------------------")
    for carte in Carti:
        print(carte)

    Carti.sort(key = autor)
    print("--------------------------------")
    for carte in Carti:
        print(carte)