def sterge_ore(D, cinema, film, ore):
    for ora in ore:
        if ora in D[cinema][film]:
            D[cinema][film].remove(ora)
            if len(D[cinema][film]) == 0:
                del D[cinema][film]
    
    L = [x for x in D[cinema]]
    return L

def cinema_film(D, ora_minima, ora_maxima, *args):
    L = []
    for cinema in args:
        for film in D[cinema]:
            gasit = False
            for t in L:
                if film in t:
                    gasit = True
                    break
            if gasit == True:
                continue


            for ora in D[cinema][film]:
                if ora_minima < ora < ora_maxima:
                    L.append((film, cinema, ora))
                    break
            else:
                for cinema2 in args:
                    if film in D[cinema2]:
                        for ora in D[cinema2][film]:
                            if ora_minima < ora < ora_maxima:
                                L.append((film, cinema2, ora))
                                break
                        else:
                            continue
                        break
    return L

if __name__ == "__main__":
    fin = open("cinema.in", "r")

    D = {}
    for line in fin:
        line = line.rstrip()
        cinema = line[:line.find("%") - 1]
        film = line[line.find("%") + 2:line.rfind("%") - 1]
        ore = line[line.rfind("%") + 2:].split(" ")

        try:
            D[cinema][film] = ore
        except:
            Cinema = {}
            Cinema[film] = ore
            D[cinema] = Cinema

    for cinema in D:
        print(cinema + ":\n\t", D[cinema])
    print(sterge_ore(D, "Cinema 1", "Elfii cofetari", ("10:00", "12:30")))
    print(cinema_film(D, "14:30", "22:00", "Cinema 1", "Cinema 2"))
