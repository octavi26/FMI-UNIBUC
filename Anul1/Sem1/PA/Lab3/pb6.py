if __name__ == "__main__":
    fin = open("data.in", "r")

    s = fin.readline().rstrip()
    k = int(fin.readline().rstrip())

    List = []
    for c in s:
        if c == " ":
            List.append(ord(c))
        elif c.islower():
            List.append((ord(c) - ord("a") + k) % 26 + ord("a"))
        else:
            List.append((ord(c) - ord("A") + k) % 26 + ord("A"))

    for e in List:
        print(chr(e), end="")

    fin.close()

