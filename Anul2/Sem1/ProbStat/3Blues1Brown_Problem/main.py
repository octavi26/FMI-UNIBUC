# P_n(k) = P_n-1(k - 1) + P_n-1(k + 1)

def recursion(n, k):
    if k == 12:
        k = 0
    if k == -1:
        k = 11

    if n == 1 and (k == 1 or k == 11):
        return 1

    if min(k, 12 - k) > n:
        return 0

    return recursion(n-1, k-1) + recursion(n - 1, k + 1)

def init_dp(n):
    dp = [[0 for x in range(12)] for y in range(n + 1)]
    dp[1][1] = 1
    dp[1][11] = 1
    for i in range(2, n + 1):
        for k in range(12):
            k_prev = k - 1 if k != 0 else 11
            k_next = k + 1 if k != 11 else 0
            dp[i][k] = dp[i - 1][k_prev] + dp[i - 1][k_next]
    return dp

def init_dp2(n):
    dp = [[0 for x in range(12)] for y in range(n + 1)]
    dp[1][1] = 1
    dp[1][0] = 1
    dp[1][11] = 1
    for i in range(2, n + 1):
        for k in range(12):
            k_prev = k - 1 if k != 0 else 11
            k_next = k + 1 if k != 11 else 0
            dp[i][k] = dp[i - 1][k_prev] + dp[i - 1][k] + dp[i - 1][k_next]
    return dp

if __name__ == "__main__":
    num_sim = 1000
    dp = init_dp(num_sim)
    for k in range(0, 12):
        print(f"{k}: {(100 * dp[num_sim][k] / 2 ** num_sim):.2f}%")

    print("---------------------------------")

    dp = init_dp2(num_sim)
    for k in range(0, 12):
        print(f"{k}: {(100 * dp[num_sim][k] / 3**num_sim):.2f}%")
    pass

# ans = 1 / 6