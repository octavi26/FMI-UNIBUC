a = b = c = 0

def f(x):
    return a * x**2 + b * x + c

if __name__ == "__main__":
    a, b, c = [float(x) for x in input().strip().split()]
    n = int(input())
    Xs = [float(x) for x in input().strip().split()]
    F = sum([f(x) for x in Xs])
    bins = [0.0]
    for i in range(n):
        bins.append(bins[-1] + f(Xs[i]) / F)
    print(*bins, sep="\n")