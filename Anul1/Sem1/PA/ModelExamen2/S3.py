if __name__ == "__main__":
    fin = open("data.in", "r")
    L = [ord(x) for x in fin.readline().strip()]
    k = int(fin.readline())
    n = len(L)

    dp = [0] * n
    sol = [-1] * n

    dp[0] = 1
    unica = True
    for i in range(1,n):
        mx = 0
        ct = 0
        for j in range(i):
            if abs(L[i] - L[j]) >= k:
                if dp[j] > mx:
                    mx = dp[j]
                    sol[i] = j
                    ct = 1
                elif dp[j] == mx:
                    ct += 1
        dp[i] = mx + 1
        if ct > 1:
            unica = False

    index = -1
    lg = 0
    for i in range(n):
        if dp[i] > lg:
            lg = dp[i]
            index = i
    
    parola = []
    while index != -1:
        parola.append(chr(L[index]))
        index = sol[index]
    
    print("".join(reversed(parola)))
    print("solutia optima este unica" if unica else "solutia optima nu este unica")