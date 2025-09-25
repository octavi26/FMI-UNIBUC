def aparitii(*nr):
    return {x: [(c, str(x).count(c)) for c in set(str(x))] for x in nr}

if __name__ == "__main__":
    D = aparitii(1011, 234, 8158558)
    print(D)
    L = [x for x in D if len(D[x]) >= 3]
    print(L)

    #   Teorema Master
    #
    # T(n) = 3T(n/3) + f(n)
    # a = 3, b = 3, p = 0
    # p = 0 < 1 = logb(a)
    # T(n) < O(n^(logb(a))) = O(n)