if __name__ == "__main__":
    fin = open("data.in")

    n = int(fin.readline())
    M = [ [int(x) for x in line.split()] for line in fin ]

    cabane = []
    for i in range(n):
        cabane.extend([(i, j) for j in range(n) if M[i][j] == -1])

    dp = [0] * n
    for i in range(n):
        dp[i] = [0] * n


    for i in range(n):
        dp[0][i] = M[0][i]

    for i in range(1,n):
        for j in range(n):
            a = 0 if j <= 0 else (dp[i - 1][j - 1] if M[i - 1][j - 1] != -1 else -100000000000000000000)
            b = dp[i - 1][j] if M[i - 1][j] != -1 else -100000000000000000000
            c = 0 if j >= n - 1 else (dp[i - 1][j + 1] if M[i - 1][j + 1] != -1 else -100000000000000000000)
            dp[i][j] = max(a, b, c) + (M[i][j] if M[i][j] != -1 else 0)

    mx, t = max([(dp[t[0]][t[1]], t) for t in cabane])
    x, y = t

    print("Gradul de oboseala maxim {}".format(mx))
    sol = [(x + 1, y + 1)]
    for i in range(x):
        nr = dp[x][y] - (M[x][y] if M[x][y] != -1 else 0)
        if y > 0 and M[x - 1][y - 1] > -1 and dp[x - 1][y - 1] == nr:
            y -= 1
        elif y < n - 1 and M[x - 1][y + 1] > -1 and dp[x - 1][y + 1] == nr:
            y += 1
        x -= 1
        sol.append((x + 1, y + 1))
    print(*reversed(sol), sep="\n")
