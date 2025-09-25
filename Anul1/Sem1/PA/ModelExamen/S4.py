def back1(k):
    for v in range(1, len(L)):
        x[k] = v
        if k <= n and x[k] not in x[1:k] and (tipar[1] == "l" and L[x[1]] in "aeiouAEIOU"):
            if k == n:
                # print(*[L[t] for t in x[1:]], sep="")
                back2(1)
            else:
                back1(k + 1)

def back2(k):
    for v in range(1, len(S)):
        y[k] = v
        if k <= m and y[k] not in y[1:k]:
            if k == m:
                #---------
                i, j = 1, 1
                cuv = []
                for c in tipar[1:]:
                    if c == "l":
                        cuv.append(L[x[i]])
                        i += 1
                    else:
                        cuv.append(S[y[j]])
                        j += 1
                print(*cuv, sep="")
                #---------
            else:
                back2(k + 1)

if __name__ == "__main__":
    tipar = " lslsll"
    n = tipar.count("l")
    m = tipar.count("s")
    L = " abcD"
    S = " @."
    x = [0] * (n+1)
    y = [0] * (n+1)
    back1(1)