import numpy as np

# PAn = probabilitatea sa fie o secventa de 3 monezi cap intr un sir de n aruncari
# PA3 = 1/8
# PA4 = P(A4|x1=C) * P(x1=C) + P(A4|x1=P) * P(x1=P)
# PA4 = P(A4|x1=C) * 1/2 +     P(A4|x1=P) * 1/2
# PA4 = 1/4        * 1/2 +     P(A3)      * 1/2
# PA4 = 3 / 16
# PA5 = P(A5|x1=C) * 1/2 + P(A5|x1=P) * 1/2
# PA5 =(P(A5|x1=C)       + P(A4)    ) / 2
# PA5 = (P(A5|x1=x2=C) + P(A5|x1=C,x2=P)) / 4 + P(A4) / 2
# PA5 = (1/2 + P(A3)) / 4 + 3/16 / 2
# PA5 = (1/2 + 1/8) / 4 + 3/32
# PA5 = 1/4
# PA6 -> x1=C: P(A6|x1=C) -> x2=C: P(A6|x1=x2=C) -> x3=C: P(A6|x1=x2=x3=C) = 1
#                                                -> x3=P: P(A6|x1=x2=C,x3=P) = A3
#                         -> x2=P: P(A6|x1=C,x2=P) = P(A4)
#     -> x1=P: P(A6|x1=P) = P(A5)
# PA6 = (P(A5) + (P(A4) + (P(A3) + 1/2) / 2) / 2) / 2
# PA6 = P(A5)/2 + P(A4)/4 + P(A3)/8 + 1/16

def solTeoretica(n):
    P = [0] * (n + 1)
    P[3] = 1/8
    if n > 3:
        P[4] = 3 / 16
    if n > 4:
        P[5] = 1/4
    for i in range(6,n+1):
        P[i] = P[i-1] / 2 + P[i - 2] / 4 + P[i - 3] / 8 + 1 / 8
    print(str(int(P[n] * 10000) / 100) + "%")

def solEmpirica(n, nr):
    sampleSize = 10000
    L = np.random.random(n * sampleSize) > 0.5
    ct = 0
    for i in range(sampleSize):
        if len([L[j:j+nr] for j in range(i * n, i*n + n - nr + 1) if list(L[j:j+nr]) == [1] * nr]) > 0:
            ct += 1

    print(str(int(ct / sampleSize * 10000) / 100) + "%")

if __name__ == "__main__":
    n = 20
    solTeoretica(n)
    solEmpirica(n, 3)