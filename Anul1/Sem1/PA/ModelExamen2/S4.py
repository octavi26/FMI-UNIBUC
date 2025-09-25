def back(k):
    for v in range(x[k-1], len(div)):
        x[k] = v
        if sum([div[t] for t in x[1:k+1]]) <= n:
            if sum([div[t] for t in x[1:k+1]]) == n:
                # if len(set(x[1:k+1])) == 2:
                    print(*[div[t] for t in x[1:k+1]], sep="+")
            else:
                back(k + 1)

if __name__ == "__main__":
    n = int(input("pipe length = "))
    div = [d for d in range(1,n) if n%d==0]
    x = [0] * (n+1)
    back(1)