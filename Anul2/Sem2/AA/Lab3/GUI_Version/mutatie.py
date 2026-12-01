if __name__ == "__main__":
    l, n = [int(x) for x in input().strip().split()]
    binary = input()
    Xs = [int(x) for x in input().strip().split()]

    L = [int(x) for x in list(binary)]
    for x in Xs:
        L[x] = 1 - L[x]

    print("".join([str(x) for x in L]))