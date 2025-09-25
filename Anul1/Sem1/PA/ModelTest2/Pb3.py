def sterge_ore( D, cinema, film, ore ):
    for ora in ore:
        if ora in D[cinema][film]:
            D[cinema][film].remove(ora)
        if len(D[cinema][film]) == 0:
            if film in D[cinema]:
                D[cinema].pop(film)

    return [x[0] for x in D[cinema].items()]

def cinema_film( D, oraMin, oraMax, *cinematografe ):
    D2 = {}
    for cinema in cinematografe:
        for film in D[cinema]:
            D2[film] = ([], {0})
            
    for cinema in cinematografe:
        for film in D[cinema]:
            D2[film][0].append(cinema)
            D2[film][1].update([x if oraMin <= x <= oraMax else 0 for x in D[cinema][film]])
            if 0 in D2[film][1]:
                D2[film][1].remove(0)

    L = []
    for film in D2:
        if len(D2[film][1]) > 0:
            L.append((film, D2[film][0][0], sorted([x for x in D2[film][1]])))

    return L

if __name__ == "__main__":
    fin = open("data.txt", "r")

    L = [ (line[:line.find('%') - 1], line[line.find('%') + 2:line.rfind('%') - 1], [x for x in line.strip()[line.rfind('%') + 2:].split()]) for line in fin.readlines() ]

    D = {}
    for cinema in L:
        D[cinema[0]] = {}
    for cinema in L:
        D[cinema[0]][cinema[1]] = cinema[2]

    print(*cinema_film(D, "13:00", "20:00", "Cinema 1", "Cinema 2", "Cinema 4"), sep="\n")
    print(*sterge_ore(D, "Cinema 1", "Minionii 2", ["12:30", "12:31", "18:30"]), sep="\n")
