if __name__ == '__main__':
    # a)
    # x0 = 0.1
    # x1 = 0.2 |
    # x2 = 0.4 |
    # x3 = 0.8 |
    # x4 = 0.6 |
    # x5 = 0.2
    # Deci xn = { 0.2, n = 4k + 1
    #           { 0.4, n = 4k + 2
    #           { 0.8, n = 4k + 3
    #           { 0.6, n = 4k
    #           { 0.1, n = 0
    # Deci x60 = 0.6
    print(0.6)

    # b)
    def calc_x(k):
        if k == 0:
            return 0.1
        last = calc_x(k-1)
        if last <= 0.5:
            return last * 2
        return last * 2 - 1
    print(calc_x(60))

    # c)
    L = []
    def calc_x_print(k):
        if k == 0:
            L.append(0.1000)
            return 0.1
        last = calc_x_print(k - 1)
        if last <= 0.5:
            L.append(int((last * 2) * 10000) / 10000)
            return last * 2
        L.append(int((last * 2 - 1) * 10000) / 10000)
        return last * 2 - 1
    calc_x_print(60)
    print(L)