import numpy as np
import matplotlib.pyplot as plt

def PS(k, n):
    s = 0
    for j in range(k, n):
        s += 1/j
    return s * k/n

if __name__ == "__main__":
    nmax = 250
    Plast = [0, 0]
    for n in range(1, nmax):
        mx = 0
        kopt = -1
        for k in range(1, n):
            p = PS(k, n)
            if p > mx:
                mx = p
                kopt = k

        Pnew = [n, kopt]
        if Pnew[1] == Plast[1]:
            plt.plot([Plast[0], Pnew[0]], [Plast[1], Pnew[1]], color='r', linewidth=2)
        Plast = Pnew

    Plast = [0, 0]
    for n in range(1, nmax):
        kopt = n  /np.e

        Pnew = [n, kopt]
        plt.plot([Plast[0], Pnew[0]], [Plast[1], Pnew[1]], color='b', linewidth=1)
        Plast = Pnew

    plt.show()

    # print(str(kopt) + ": " + str(int(PS(kopt, n) * 10000)/100) + "%")
    #
    # sampleSize = 100000
    # ct = 0
    # for i in range(sampleSize):
    #     per = np.random.permutation(n) + 1
    #     k_tilda = min(per[:kopt])
    #     choose = per[-1]
    #     for x in per[kopt:]:
    #         if x < k_tilda:
    #             choose = x
    #             break
    #     if choose == 1:
    #         ct+=1
    #
    # print(str(int(ct / sampleSize * 10000) / 100) + "%")