def Situatie(Elevi, crediteMinime):
    for elev in Elevi:
        if 0 in elev[2]:
            elev.append(False)
        elif sum(elev[2]) < crediteMinime:
            elev.append(False)
        else:
            elev.append(True)

def grupa(elev):
    return elev[1], elev[0]

def promovati(elev):
    return ~elev[3], elev[0], elev[1], elev[2]

def suma(elev):
    return -sum(elev[2]), elev[1], elev[0]

def ultima(elev):
    return elev[1], ~elev[3], -sum(elev[2]), elev[0]

if __name__ == "__main__":
    Elevi = [ ["Ion", 133, (5, 7, 9, 10, 6)],
              ["Marcel", 143, (7, 0, 1, 1, 2)],
              ["Marius", 151, (1, 1, 1, 1, 1)],
              ["Alexadnra", 133, (5, 7)],
              ["Diana", 152, (2, 7)] ]
    crediteMinime = 10
    Situatie(Elevi, crediteMinime)

    Elevi.sort(key = grupa)
    print("--------------------------------")
    for elev in Elevi:
        print(elev)

    Elevi.sort(key = promovati)
    print("--------------------------------")
    for elev in Elevi:
        print(elev)

    Elevi.sort(key = suma)
    print("--------------------------------")
    for elev in Elevi:
        print(elev)

    Elevi.sort(key = ultima)
    print("--------------------------------")
    for elev in Elevi:
        print(elev)