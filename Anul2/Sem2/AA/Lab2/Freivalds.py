import numpy as np
mod = 1000000007

def read(n):
    A = [[] for _ in range(n)]
    for i in range(n):
        A[i] = [int(x) for x in input().strip().split()]
    return A

def mult(A, v):
    n = len(v)
    R = []
    for i in range(n):
        r = 0
        for j in range(n):
            r += (A[i][j] * v[j]) % mod
        R.append(r)
    return R

def Freivalds(n, A, B, C):
    v = [int(x) for x in (np.random.random(n) < 1/2)]
    R1 = mult(A, mult(B, v))
    R2 = mult(C, v)
    return R1 == R2

def sol(k):
    n = int(input())

    A = read(n)
    B = read(n)
    C = read(n)

    for _ in range(k):
        if not Freivalds(n, A, B, C):
            print("NO")
            return
    print("YES")

if __name__ == "__main__":
    sol(3)