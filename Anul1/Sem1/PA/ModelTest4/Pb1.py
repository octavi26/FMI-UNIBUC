if __name__ == "__main__":
    fin = open("text.in", "r")
    fout = open("text.out", "w")

    text = fin.read().lower()
    D = {}
    total = 0

    for char in text:
        if char.isalpha():
            total += 1
            try:
                D[char] += 1
            except:
                D[char] = 1

    for char in D:
        D[char] /= total

    D = {t[0]: t[1] for t in sorted(D.items(), key=lambda t: (-t[1], t[0]))}

    for char in D:
        print(f"{char}: {int(D[char]*1000)/1000}", file=fout)

    fin.close()
    fout.close()