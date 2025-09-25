if __name__ == "__main__":
    fin = open("data.txt", "r")
    L = [ [int(y) for y in x.split()] for x in fin.readlines()]

    print(L[2][2])
    