def durata(ora):
    L = ora.split(":")
    return int(L[0]) * 60 + int(L[1])

def playlist(D, *genuri, durata_minima="02:00", durata_maxima="03:30"):
    L = []

    for gen in genuri:
        for artist in D[gen]:
            for song in D[gen][artist]:
                if durata_minima <= song[1] <= durata_maxima:
                    L.append((gen, artist, *song))

    return sorted(L, key = lambda T: (-durata(T[3]), T[1], T[2]))

def adauga_melodie(D, gen, titlu, artist, time):
    if gen not in D:
        print("Nu exista acest gen muzical.")
        return
    
    if artist not in D[gen]:
        D[gen][artist] = [(titlu, time)]
    else:
        D[gen][artist].append((titlu, time))

    nr = 0
    for art in D[gen]:
        nr += len(D[gen][art])

    print(f"Genul {gen} contine acum {nr} melodii.")

if __name__ == "__main__":
    fin = open("melodii.in", "r")
    text = fin.readlines()

    D = {}

    i = 0
    while i < len(text):
        gen = text[i].strip()[text[i].rfind(">") + 2:]
        D[gen] = {}
        i += 1
        while i < len(text) and ">" not in text[i]:
            line = text[i].strip()
            title = line[:line.find("/") - 1]
            artist = line[line.find("/") + 2:line.rfind("/") - 1]
            time = line[line.rfind("/") + 2:]
            # print(f"{gen}: {title}, {artist}, {time}")
            try:
                D[gen][artist].append((title, time))
            except:
                D[gen][artist] = [(title, time)]
            i += 1

    adauga_melodie(D, "Pop", "Meet me there", "TJ", "03:15")
    print(*playlist(D, "Rock", "Hip-hop"), sep="\n")